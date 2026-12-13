"""Cadenas de conversación del asistente y cliente del modelo servido por vLLM."""

import logging
import os
import re
import time
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, cast

import openai
from langchain_core.documents import Document
from langchain_core.exceptions import OutputParserException
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    BaseMessage,
    HumanMessage,
    ToolCall,
    ToolMessage,
)
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ValidationError

import rag
from entorno import es_error_certificado, problema_certificado
from esquemas import PRD, DeteccionFase, DocumentoTecnico, TecnologiasExtraidas
from fases import destinos_desde
from prompts import (
    CONVERSACION_FINALIZADO_PROMPT,
    CONVERSACION_PRODUCTO_PROMPT,
    CONVERSACION_TECNICA_PROMPT,
    DETECTAR_FASE_PROMPT,
    DOCUMENTO_TECNICO_PROMPT,
    EXTRAER_TECNOLOGIAS_PROMPT,
    MENSAJE_CORRECCION,
    PRD_PROMPT,
    RESUMEN_ETAPA_PROMPT,
)

logger = logging.getLogger(__name__)

PATRON_RAZONAMIENTO = re.compile(r"<think>.*?</think>", re.DOTALL)
ETIQUETA_RAZONAMIENTO_INICIO = "<think>"
ETIQUETA_RAZONAMIENTO_FIN = "</think>"
MAX_MENSAJES_DETECCION = 6
MENSAJE_FASE_INVALIDA = "El modelo no devolvió una fase válida"
MENSAJE_CERTIFICADO = (
    "No se ha podido verificar el certificado HTTPS del servidor. Indica el certificado CA "
    "en SSL_CERT_FILE dentro de .env y reinicia la aplicación."
)
MENSAJE_TECNOLOGIAS_INVALIDAS = "El modelo no devolvió una lista de tecnologías válida"
# Ventana de contexto por defecto si ni .env ni el servidor la indican (tokens).
VENTANA_POR_DEFECTO = 16384
# Estimación conservadora de caracteres por token para texto en español.
CARACTERES_POR_TOKEN = 3
MAX_ERRORES_RESUMEN = 3
LONGITUD_MAX_ERROR = 120
MENSAJE_SIN_FUENTES = "El corpus no aportó fuentes aplicables para este producto."
MENSAJE_RESUMEN_VACIO = "El modelo no devolvió un resumen de la etapa"
NOMBRE_HERRAMIENTA = "buscar_documentacion_tecnica"
# Búsquedas al corpus que Python atiende en una misma respuesta; el resto de llamadas se ignoran.
MAX_LLAMADAS_HERRAMIENTA = 3
# Fases en las que el modelo dispone de la herramienta de consulta del corpus.
FASES_CON_HERRAMIENTA = frozenset({"tecnica"})
MENSAJE_CORPUS_NO_DISPONIBLE = (
    "El corpus técnico no está disponible en este momento; no se ha podido consultar."
)
MENSAJE_CONSULTA_INVALIDA = "La llamada no es válida; no se ha consultado el corpus."


class ErrorModelo(Exception):
    """Error del servidor de modelos con un mensaje legible para la interfaz."""


class ErrorGeneracion(Exception):
    """El modelo no produjo un documento válido tras el reintento."""


def _describir_llm(llm: BaseChatModel) -> str:
    """Describe el modelo y la URL del cliente para el registro, sin credenciales."""
    modelo = getattr(llm, "model_name", "desconocido")
    url = getattr(llm, "openai_api_base", "desconocida")
    return f"modelo={modelo}, url={url}"


def _comprobar_certificado() -> None:
    """Lanza ErrorModelo con un mensaje claro si SSL_CERT_FILE no es un certificado válido."""
    problema = problema_certificado()
    if problema:
        logger.error("Certificado CA no válido: %s", problema)
        raise ErrorModelo(problema)


def crear_llm(
    base_url: str, api_key: str, modelo: str, temperatura: float
) -> ChatOpenAI:
    """Crea el cliente de chat para el servidor vLLM con API compatible con OpenAI.

    La verificación HTTPS la hace httpx con SSL_CERT_FILE si está definida (ver .env.example).
    """
    if not modelo.strip():
        raise ErrorModelo("No hay ningún modelo seleccionado")
    _comprobar_certificado()
    return ChatOpenAI(
        base_url=base_url.strip(),
        api_key=api_key.strip() or "EMPTY",
        model=modelo.strip(),
        temperature=temperatura,
        use_responses_api=False,
        timeout=120,
        max_retries=1,
    )


def listar_modelos(base_url: str, api_key: str) -> list[str]:
    """Consulta al servidor los modelos servidos y los devuelve ordenados."""
    _comprobar_certificado()
    url = base_url.strip()
    try:
        with openai.OpenAI(
            base_url=url, api_key=api_key.strip() or "EMPTY", timeout=10
        ) as cliente:
            respuesta = cliente.models.list()
    except openai.APIConnectionError as error:
        logger.error("No se han podido listar los modelos (url=%s)", url, exc_info=True)
        if es_error_certificado(error):
            raise ErrorModelo(MENSAJE_CERTIFICADO) from error
        raise ErrorModelo(
            f"El servidor no es accesible en {url}. Revisa la URL y que vLLM esté en marcha."
        ) from error
    except openai.AuthenticationError as error:
        logger.error(
            "El servidor ha rechazado la clave de API al listar modelos (url=%s)",
            url,
            exc_info=True,
        )
        raise ErrorModelo("El servidor ha rechazado la clave de API") from error
    except openai.APIStatusError as error:
        estado = error.status_code
        logger.error(
            "Error HTTP %s al listar modelos (url=%s)", estado, url, exc_info=True
        )
        raise ErrorModelo(
            f"El servidor respondió con un error HTTP {estado}"
        ) from error
    return sorted(modelo.id for modelo in respuesta.data)


def estimar_tokens(texto: str) -> int:
    """Estimación conservadora de los tokens de un texto (sin tokenizador)."""
    return len(texto) // CARACTERES_POR_TOKEN + 1


@lru_cache(maxsize=16)
def _ventana_del_servidor(base_url: str, api_key: str, modelo: str) -> int | None:
    """Lee max_model_len del modelo en /v1/models (vLLM lo publica); None si no está."""
    try:
        with openai.OpenAI(
            base_url=base_url, api_key=api_key or "EMPTY", timeout=10
        ) as cliente:
            for entrada in cliente.models.list().data:
                if entrada.id == modelo:
                    valor = getattr(entrada, "max_model_len", None)
                    return int(valor) if valor else None
    except (openai.OpenAIError, ValueError, TypeError):
        logger.warning(
            "No se ha podido leer la ventana del modelo en %s", base_url, exc_info=True
        )
    return None


def ventana_contexto(llm: BaseChatModel) -> int:
    """Ventana de contexto del modelo en tokens (prompt más respuesta).

    Orden: VLLM_CONTEXTO_MAXIMO del .env; max_model_len publicado por vLLM en /v1/models;
    VENTANA_POR_DEFECTO.
    """
    configurada = os.getenv("VLLM_CONTEXTO_MAXIMO", "").strip()
    if configurada.isdigit():
        return int(configurada)
    if isinstance(llm, ChatOpenAI):
        clave = llm.openai_api_key.get_secret_value() if llm.openai_api_key else ""
        servidor = _ventana_del_servidor(
            str(llm.openai_api_base or ""), clave, llm.model_name
        )
        if servidor:
            return servidor
    logger.warning(
        "Ventana de contexto desconocida; se usa %d tokens", VENTANA_POR_DEFECTO
    )
    return VENTANA_POR_DEFECTO


def presupuesto_contexto_rag(prompt_fijo: str, llm: BaseChatModel) -> tuple[int, int]:
    """Caracteres disponibles para el contexto del corpus y ventana usada.

    Resta a la ventana del modelo la reserva para la respuesta (VLLM_RESERVA_SALIDA, por
    defecto 4096 tokens), lo que ocupa el resto del prompt y un margen de seguridad.
    """
    ventana = ventana_contexto(llm)
    reserva = int(os.getenv("VLLM_RESERVA_SALIDA", "4096") or 4096)
    libres = ventana - reserva - estimar_tokens(prompt_fijo) - 256
    return max(libres, 0) * CARACTERES_POR_TOKEN, ventana


def a_mensajes_langchain(mensajes: list[dict[str, str]]) -> list[BaseMessage]:
    """Convierte los mensajes de la sesión en mensajes de LangChain, ignorando otros roles."""
    convertidos: list[BaseMessage] = []
    for mensaje in mensajes:
        contenido = mensaje.get("contenido", "")
        if mensaje.get("rol") == "user":
            convertidos.append(HumanMessage(content=contenido))
        elif mensaje.get("rol") == "assistant":
            convertidos.append(AIMessage(content=contenido))
    return convertidos


def limpiar_respuesta(texto: str) -> str:
    """Quita el razonamiento <think> de los modelos que lo emiten y los espacios sobrantes."""
    return PATRON_RAZONAMIENTO.sub("", texto).strip()


def _traducir_error_openai(error: openai.APIError, contexto: str) -> ErrorModelo:
    """Registra un error del servidor de modelos y devuelve el ErrorModelo con su mensaje."""
    if isinstance(error, openai.APITimeoutError):
        logger.error(
            "Tiempo de espera agotado al responder (%s)", contexto, exc_info=True
        )
        return ErrorModelo(
            "El modelo tardó demasiado en responder. Reenvía el mensaje."
        )
    if isinstance(error, openai.APIConnectionError):
        logger.error("Sin conexión con el servidor vLLM (%s)", contexto, exc_info=True)
        if es_error_certificado(error):
            return ErrorModelo(MENSAJE_CERTIFICADO)
        return ErrorModelo(
            "No se puede conectar con el servidor vLLM. Revisa la URL en la barra lateral."
        )
    if isinstance(error, openai.AuthenticationError):
        logger.error(
            "El servidor ha rechazado la clave de API (%s)", contexto, exc_info=True
        )
        return ErrorModelo("El servidor ha rechazado la clave de API")
    if isinstance(error, openai.NotFoundError):
        logger.error(
            "El servidor no tiene servido el modelo (%s)", contexto, exc_info=True
        )
        return ErrorModelo(
            "El servidor no tiene servido el modelo seleccionado. Revisa el nombre del modelo."
        )
    if isinstance(error, openai.APIStatusError):
        estado = error.status_code
        logger.error("Error HTTP %s del servidor (%s)", estado, contexto, exc_info=True)
        return ErrorModelo(f"El servidor respondió con un error HTTP {estado}")
    logger.error(
        "Error inesperado del servidor de modelos (%s)", contexto, exc_info=True
    )
    return ErrorModelo("Error al consultar el servidor de modelos")


def _prompt_conversacion(fase: str) -> ChatPromptTemplate:
    """Plantilla de conversación de la fase indicada."""
    prompts: dict[str, ChatPromptTemplate] = {
        "producto": CONVERSACION_PRODUCTO_PROMPT,
        "tecnica": CONVERSACION_TECNICA_PROMPT,
        "finalizado": CONVERSACION_FINALIZADO_PROMPT,
    }
    if fase not in prompts:
        raise ValueError(f"Fase desconocida: {fase}")
    return prompts[fase]


def detectar_fase(
    mensaje: str, historial: list[BaseMessage], fase: str, llm: BaseChatModel
) -> str:
    """Devuelve la fase que el usuario pide en su último mensaje, o «ninguna».

    Solo se envían los últimos mensajes del historial para ahorrar tokens. Los errores de la API
    se traducen a ErrorModelo; una salida que no cumple el esquema también lo produce.
    """
    cadena = DETECTAR_FASE_PROMPT | llm.with_structured_output(
        DeteccionFase, method="json_schema"
    )
    contexto = f"detección de fase, fase={fase}, {_describir_llm(llm)}"
    variables = {
        "fase_actual": fase,
        "destinos_posibles": ", ".join(f"«{d}»" for d in destinos_desde(fase))
        or "ninguna",
        "historial": historial[-MAX_MENSAJES_DETECCION:],
        "mensaje": mensaje,
    }
    try:
        deteccion = cadena.invoke(variables)
    except openai.APIError as error:
        raise _traducir_error_openai(error, contexto) from error
    except openai.OpenAIError as error:
        logger.error("Error del cliente del modelo en %s", contexto, exc_info=True)
        raise ErrorModelo(MENSAJE_FASE_INVALIDA) from error
    except (ValidationError, OutputParserException) as error:
        logger.error(
            "La salida del modelo no cumple el esquema de fase (%s)",
            contexto,
            exc_info=True,
        )
        raise ErrorModelo(MENSAJE_FASE_INVALIDA) from error
    if not isinstance(deteccion, DeteccionFase):
        logger.error("El modelo no devolvió una fase (%s)", contexto)
        raise ErrorModelo(MENSAJE_FASE_INVALIDA)
    solicitada = deteccion.fase_solicitada
    if solicitada == fase:
        # Pedir la fase en la que ya se está no es un cambio: se trata como mensaje normal.
        logger.info(
            "Fase detectada igual a la actual (%s); se trata como «ninguna»", fase
        )
        solicitada = "ninguna"
    logger.info("Fase detectada: fase=%s, fase_solicitada=%s", fase, solicitada)
    return solicitada


def _longitud_prefijo_final(texto: str, etiqueta: str) -> int:
    """Longitud del final de texto que puede ser el inicio de la etiqueta (sin estar completa)."""
    for longitud in range(min(len(texto), len(etiqueta) - 1), 0, -1):
        if texto.endswith(etiqueta[:longitud]):
            return longitud
    return 0


def _texto_visible(trozos: Iterable[str]) -> Iterator[str]:
    """Emite el texto fuera de los bloques de razonamiento, aunque las etiquetas vengan partidas.

    Lo que puede ser el inicio de una etiqueta se retiene hasta el siguiente trozo. Un bloque sin
    cerrar al terminar el flujo se descarta.
    """
    dentro = False
    pendiente = ""
    for trozo in trozos:
        pendiente += trozo
        while True:
            etiqueta = (
                ETIQUETA_RAZONAMIENTO_FIN if dentro else ETIQUETA_RAZONAMIENTO_INICIO
            )
            posicion = pendiente.find(etiqueta)
            if posicion >= 0:
                if not dentro and posicion > 0:
                    yield pendiente[:posicion]
                pendiente = pendiente[posicion + len(etiqueta) :]
                dentro = not dentro
                continue
            retenido = _longitud_prefijo_final(pendiente, etiqueta)
            corte = len(pendiente) - retenido
            if not dentro and corte > 0:
                yield pendiente[:corte]
            pendiente = pendiente[corte:]
            break
    if not dentro and pendiente:
        yield pendiente


def filtrar_razonamiento(trozos: Iterable[str]) -> Iterator[str]:
    """Quita los bloques <think> de un flujo de texto y los espacios iniciales del primer trozo."""
    inicio = True
    for texto in _texto_visible(trozos):
        if inicio:
            texto = texto.lstrip()
            if not texto:
                continue
            inicio = False
        yield texto


@tool
def buscar_documentacion_tecnica(consulta: str) -> str:
    """Busca en el corpus técnico de referencia información sobre una tecnología, framework,
    base de datos, patrón o práctica de desarrollo (capacidades, limitaciones, criterios de
    elección, buenas prácticas, integración). Úsala solo cuando el usuario pregunte por
    información técnica concreta; no la uses para preguntas sobre el producto ni para responder
    a una pregunta del asistente. La consulta debe ser autocontenida.
    """
    raise RuntimeError(
        "La aplicación ejecuta esta herramienta, no la función directamente"
    )


@dataclass(frozen=True)
class EventoTexto:
    """Trozo de texto visible de la respuesta del asistente."""

    texto: str


@dataclass(frozen=True)
class EventoBusqueda:
    """El modelo ha pedido consultar el corpus con esta consulta."""

    consulta: str


@dataclass(frozen=True)
class EventoFuentes:
    """Ficheros y secciones de los fragmentos que se han usado en la respuesta."""

    referencias: list[tuple[str, list[str]]]


EventoConversacion = EventoTexto | EventoBusqueda | EventoFuentes


def _texto_del_trozo(contenido: str | list[str | dict[str, Any]]) -> str:
    """Texto de un trozo: el contenido si es cadena, o sus partes de texto si es una lista."""
    if isinstance(contenido, str):
        return contenido
    return "".join(
        parte if isinstance(parte, str) else str(parte.get("text", ""))
        for parte in contenido
        if isinstance(parte, str) or parte.get("type") == "text"
    )


@dataclass
class _FlujoModelo:
    """Trozos de una respuesta del modelo en streaming, con el mensaje completo acumulado."""

    trozos: Iterable[AIMessageChunk]
    mensaje: AIMessageChunk | None = None

    def textos(self) -> Iterator[str]:
        """Texto de cada trozo; mientras avanza, acumula el mensaje completo."""
        for trozo in self.trozos:
            self.mensaje = trozo if self.mensaje is None else self.mensaje + trozo
            texto = _texto_del_trozo(trozo.content)
            if texto:
                yield texto


def _emitir_texto(flujo: _FlujoModelo) -> Iterator[EventoTexto]:
    """Emite el texto visible de un flujo, sin el razonamiento, con un único filtro de estado."""
    for texto in filtrar_razonamiento(flujo.textos()):
        yield EventoTexto(texto)


def _consulta_de(llamada: ToolCall) -> str | None:
    """Consulta de una llamada a la herramienta, o None si el nombre o el argumento no sirven."""
    if llamada["name"] != NOMBRE_HERRAMIENTA:
        return None
    consulta = llamada["args"].get("consulta")
    if not isinstance(consulta, str) or not consulta.strip():
        return None
    return consulta.strip()


def _consultar_corpus(
    consulta: str, cache: dict[str, list[Document]] | None
) -> tuple[str, list[Document]]:
    """Ejecuta la búsqueda y devuelve el texto para el modelo y los fragmentos encontrados.

    Cualquier fallo del corpus se registra y se devuelve como texto, para que el modelo responda
    sin él. La consulta no se registra porque procede del mensaje del usuario.
    """
    try:
        documentos = rag.buscar_fragmentos(consulta, cache=cache)
    except Exception:
        logger.error(
            "No se ha podido consultar el corpus desde la herramienta", exc_info=True
        )
        return MENSAJE_CORPUS_NO_DISPONIBLE, []
    return rag.formatear_fragmentos_herramienta(documentos), documentos


def responder_conversacion_stream(
    mensaje: str,
    historial: list[BaseMessage],
    fase: str,
    llm: BaseChatModel,
    cache: dict[str, list[Document]] | None = None,
) -> Iterator[EventoConversacion]:
    """Emite la respuesta de un turno en eventos: texto, búsquedas al corpus y fuentes.

    El modelo puede pedir la herramienta en su primera respuesta. Python atiende como máximo
    MAX_LLAMADAS_HERRAMIENTA búsquedas y luego pide la respuesta final al modelo sin herramientas.
    Un error de la API durante la emisión se traduce a ErrorModelo.
    """
    mensajes = _prompt_conversacion(fase).format_messages(
        historial=historial, mensaje=mensaje
    )
    contexto = f"conversación fase={fase}, {_describir_llm(llm)}"
    try:
        # La herramienta solo se ofrece en la fase técnica; en el resto el modelo no la recibe.
        modelo = (
            llm.bind_tools([buscar_documentacion_tecnica])
            if fase in FASES_CON_HERRAMIENTA
            else llm
        )
        primera = _FlujoModelo(cast(Iterator[AIMessageChunk], modelo.stream(mensajes)))
        yield from _emitir_texto(primera)
        if primera.mensaje is None or not primera.mensaje.tool_calls:
            return

        pedidas = primera.mensaje.tool_calls
        llamadas = pedidas[:MAX_LLAMADAS_HERRAMIENTA]
        if len(pedidas) > len(llamadas):
            logger.warning(
                "El modelo pidió %d búsquedas; solo se atienden %d",
                len(pedidas),
                len(llamadas),
            )
        resultados: list[ToolMessage] = []
        documentos: list[Document] = []
        for llamada in llamadas:
            consulta = _consulta_de(llamada)
            if consulta is None:
                logger.warning(
                    "Llamada a la herramienta no válida (nombre=%s)", llamada["name"]
                )
                contenido = MENSAJE_CONSULTA_INVALIDA
            else:
                yield EventoBusqueda(consulta)
                contenido, encontrados = _consultar_corpus(consulta, cache)
                documentos.extend(encontrados)
            resultados.append(
                ToolMessage(content=contenido, tool_call_id=llamada["id"] or "")
            )
        logger.info(
            "Herramienta del corpus: búsquedas=%d, fragmentos=%d",
            len(llamadas),
            len(documentos),
        )

        # Segunda llamada sin herramientas: el mensaje de la herramienta solo se puede usar aquí.
        pedido = AIMessage(content=primera.mensaje.content, tool_calls=llamadas)
        segunda = _FlujoModelo(
            cast(Iterator[AIMessageChunk], llm.stream([*mensajes, pedido, *resultados]))
        )
        yield from _emitir_texto(segunda)
        yield EventoFuentes(rag.referencias(documentos))
    except openai.APIError as error:
        raise _traducir_error_openai(error, contexto) from error
    except openai.OpenAIError as error:
        logger.error("Error del cliente del modelo en %s", contexto, exc_info=True)
        raise ErrorModelo(
            f"Error del cliente del modelo: {type(error).__name__}"
        ) from error


def cerrar_respuesta(texto: str) -> str:
    """Limpia la respuesta completa del chat; si queda vacía, lanza ErrorModelo."""
    respuesta = limpiar_respuesta(texto)
    if not respuesta:
        logger.warning("El modelo ha devuelto una respuesta vacía")
        raise ErrorModelo("El modelo devolvió una respuesta vacía")
    return respuesta


def formatear_referencias(referencias: list[tuple[str, list[str]]]) -> str:
    """Bloque «Fuentes consultadas» con cada fichero y sus secciones; vacío si no hay ninguno."""
    if not referencias:
        return ""
    lineas = [
        f"- `{fichero}`" + (f" ({'; '.join(secciones)})" if secciones else "")
        for fichero, secciones in referencias
    ]
    return "\n\n**Fuentes consultadas:**\n" + "\n".join(lineas)


def responder_conversacion(
    mensaje: str, historial: list[BaseMessage], fase: str, llm: BaseChatModel
) -> str:
    """Devuelve la respuesta completa de un turno, con el bloque de fuentes si hubo búsquedas.

    Las referencias las añade la aplicación; el modelo no las escribe.
    """
    textos: list[str] = []
    referencias: list[tuple[str, list[str]]] = []
    for evento in responder_conversacion_stream(mensaje, historial, fase, llm):
        if isinstance(evento, EventoTexto):
            textos.append(evento.texto)
        elif isinstance(evento, EventoFuentes):
            referencias = evento.referencias
    return cerrar_respuesta("".join(textos)) + formatear_referencias(referencias)


def resumir_etapa_stream(
    historial: list[BaseMessage], etapa: str, siguiente: str, llm: BaseChatModel
) -> Iterator[str]:
    """Emite en trozos el resumen de la etapa que se deja, sin el razonamiento del modelo.

    Los errores de la API durante la emisión se traducen a ErrorModelo.
    """
    cadena = RESUMEN_ETAPA_PROMPT | llm | StrOutputParser()
    contexto = f"resumen de etapa, {_describir_llm(llm)}"
    variables = {"historial": historial, "etapa": etapa, "siguiente": siguiente}
    try:
        yield from filtrar_razonamiento(cadena.stream(variables))
    except openai.APIError as error:
        raise _traducir_error_openai(error, contexto) from error


def cerrar_resumen(texto: str) -> str:
    """Limpia el resumen completo de una etapa; si queda vacío, lanza ErrorModelo."""
    resumen = limpiar_respuesta(texto)
    if not resumen:
        logger.warning("El modelo ha devuelto un resumen vacío")
        raise ErrorModelo(MENSAJE_RESUMEN_VACIO)
    logger.info("Resumen de etapa generado: longitud=%d", len(resumen))
    return resumen


def resumir_etapa(
    historial: list[BaseMessage], etapa: str, siguiente: str, llm: BaseChatModel
) -> str:
    """Genera el resumen en español de la etapa que se deja y la frase que introduce la siguiente.

    Une el flujo de resumir_etapa_stream. Los errores de la API se traducen a ErrorModelo y un
    resumen vacío también lo produce.
    """
    return cerrar_resumen(
        "".join(resumir_etapa_stream(historial, etapa, siguiente, llm))
    )


def formatear_preferencias(preferencias: list[dict[str, str] | str]) -> str:
    """Convierte las preferencias técnicas en bloques de texto para los prompts.

    Cada par pregunta y respuesta se muestra como «Pregunta del asistente» seguida de «Respuesta
    del usuario», para que una respuesta como «la opción A» se interprete con su pregunta. Una
    cadena suelta se trata como respuesta sin pregunta. Sin bloques devuelve «(ninguna)».
    """
    bloques: list[str] = []
    for preferencia in preferencias:
        if isinstance(preferencia, str):
            pregunta, respuesta = "", preferencia.strip()
        else:
            pregunta = preferencia.get("pregunta", "").strip()
            respuesta = preferencia.get("respuesta", "").strip()
        if not respuesta:
            continue
        if pregunta:
            bloques.append(
                f"Pregunta del asistente: {pregunta}\nRespuesta del usuario: {respuesta}"
            )
        else:
            bloques.append(f"Respuesta del usuario: {respuesta}")
    return "\n\n".join(bloques) or "(ninguna)"


def extraer_tecnologias(
    prd_markdown: str, preferencias: list[dict[str, str] | str], llm: BaseChatModel
) -> TecnologiasExtraidas:
    """Pide al modelo las tecnologías del producto y sus consultas con salida estructurada.

    Las preferencias se envían como pares de pregunta del asistente y respuesta del usuario (ver
    formatear_preferencias); si no hay ninguna, como «(ninguna)».
    """
    texto_preferencias = formatear_preferencias(preferencias)
    try:
        extraidas = _generar_estructurado(
            EXTRAER_TECNOLOGIAS_PROMPT,
            {"prd": prd_markdown, "preferencias": texto_preferencias},
            TecnologiasExtraidas,
            llm,
            "extracción de tecnologías",
        )
    except ErrorGeneracion as error:
        # Se mantiene ErrorModelo para que la aplicación use el respaldo con las preferencias.
        raise ErrorModelo(str(error)) from error
    logger.info(
        "Tecnologías extraídas: %s; integraciones: %d",
        ", ".join(
            f"{tecnologia.nombre} ({tecnologia.estado}, {len(tecnologia.consultas)} consultas)"
            for tecnologia in extraidas.tecnologias
        )
        or "ninguna",
        len(extraidas.integraciones),
    )
    return extraidas


def _describir_errores(error: Exception) -> list[str]:
    """Resume un error de validación con la ruta del campo y el motivo, sin el contenido recibido.

    El texto de ValidationError incluye los valores enviados por el modelo, así que solo se usan
    la ruta y el mensaje de cada error.
    """
    if not isinstance(error, ValidationError):
        return ["la salida no cumple el esquema"]
    descripciones: list[str] = []
    for detalle in error.errors():
        ruta = ".".join(str(parte) for parte in detalle["loc"]) or "documento"
        motivo = str(detalle["msg"]).removeprefix("Value error, ")
        if motivo == "Field required":
            motivo = "falta el campo obligatorio"
        descripciones.append(f"{ruta}: {motivo}")
    return descripciones or ["el documento no cumple el esquema"]


def _resumir_errores(errores: list[str]) -> str:
    """Une como máximo MAX_ERRORES_RESUMEN errores, recortados a LONGITUD_MAX_ERROR caracteres."""
    recortados = [
        (
            error
            if len(error) <= LONGITUD_MAX_ERROR
            else error[: LONGITUD_MAX_ERROR - 3] + "..."
        )
        for error in errores[:MAX_ERRORES_RESUMEN]
    ]
    return "; ".join(recortados) or "salida vacía"


def _generar_estructurado[T: BaseModel](
    prompt: ChatPromptTemplate,
    variables: dict[str, Any],
    esquema: type[T],
    llm: BaseChatModel,
    nombre: str,
) -> T:
    """Genera un objeto validado con salida estructurada y un único reintento corregido.

    Si la salida no cumple el esquema, se repite una vez añadiendo los errores al prompt. Si
    vuelve a fallar, lanza ErrorGeneracion. Los errores de la API se traducen a ErrorModelo.
    """
    inicio = time.perf_counter()
    contexto = f"{nombre}, {_describir_llm(llm)}"
    estructurado = llm.with_structured_output(esquema, method="json_schema")
    mensajes = prompt.format_messages(**variables)
    errores: list[str] = []
    for intento in (1, 2):
        if intento == 1:
            mensajes_intento = mensajes
        else:
            correccion = MENSAJE_CORRECCION.format(errores=_resumir_errores(errores))
            mensajes_intento = [*mensajes, HumanMessage(content=correccion)]
        try:
            resultado = estructurado.invoke(mensajes_intento)
        except openai.LengthFinishReasonError:
            # La respuesta se cortó por longitud (frecuente si el modelo razona antes del JSON).
            errores = [
                "la respuesta se cortó por longitud; sé más conciso y no repitas contenido"
            ]
        except openai.ContentFilterFinishReasonError:
            errores = ["el servidor filtró la respuesta por su contenido"]
        except openai.APIError as error:
            raise _traducir_error_openai(error, contexto) from error
        except openai.OpenAIError as error:
            logger.error("Error del cliente del modelo en %s", contexto, exc_info=True)
            raise ErrorModelo(
                f"Error del cliente del modelo: {type(error).__name__}"
            ) from error
        except (ValidationError, OutputParserException) as error:
            errores = _describir_errores(error)
        else:
            if isinstance(resultado, esquema):
                logger.info(
                    "Generado %s: intentos=%d, duración=%.2f s",
                    nombre,
                    intento,
                    time.perf_counter() - inicio,
                )
                return resultado
            errores = ["el modelo no devolvió datos"]
        logger.warning(
            "Salida no válida para %s (intento %d): %s",
            nombre,
            intento,
            _resumir_errores(errores),
        )
    logger.error("No se ha podido generar %s tras el reintento (%s)", nombre, contexto)
    raise ErrorGeneracion(
        f"El modelo no generó un resultado válido para «{nombre}» tras el reintento. "
        f"Errores: {_resumir_errores(errores)}."
    )


def generar_prd(historial: list[BaseMessage], llm: BaseChatModel) -> PRD:
    """Genera el PRD validado a partir de toda la conversación."""
    return _generar_estructurado(PRD_PROMPT, {"historial": historial}, PRD, llm, "PRD")


PATRON_RUTA_MD = re.compile(r"^\s*(.+?\.md)(?=\s|[|,;(:]|$)")


def _ruta_de_fuente(valor: str) -> str:
    """Ruta del fichero de una fuente. Si el modelo añade la sección tras «.md», se descarta."""
    coincidencia = PATRON_RUTA_MD.match(valor)
    return coincidencia.group(1) if coincidencia else valor.strip()


def _filtrar_fuentes(
    fuentes: list[dict[str, str]], validas: list[str] | None
) -> list[dict[str, str]]:
    """Normaliza las rutas y descarta las que no aparecen en las recuperadas (si se indican).

    Una misma ruta aparece una sola vez aunque el modelo la repita con distintas secciones.
    """
    if validas is None:
        return fuentes
    permitidas = {valor.strip() for valor in validas}
    resultado: list[dict[str, str]] = []
    vistas: set[str] = set()
    descartadas: list[str] = []
    for fuente in fuentes:
        ruta = _ruta_de_fuente(fuente["fuente"])
        if ruta not in permitidas:
            descartadas.append(fuente["fuente"])
            continue
        if ruta not in vistas:
            vistas.add(ruta)
            resultado.append({**fuente, "fuente": ruta})
    if descartadas:
        logger.warning(
            "Fuentes descartadas por no estar en el contexto recuperado: %s",
            ", ".join(descartadas),
        )
    return resultado


def _anadir_temas(existentes: list[str], temas: list[str]) -> list[str]:
    """Añade un aviso por tema sin cobertura, sin repetir ninguna entrada (sin mayúsculas)."""
    resultado = list(existentes)
    vistos = {entrada.strip().lower() for entrada in resultado}
    for tema in temas:
        entrada = (
            f"{tema.strip()}: el corpus no contiene información específica; las decisiones sobre "
            "esta tecnología no se apoyan en fuentes del corpus."
        )
        if entrada.lower() not in vistos:
            resultado.append(entrada)
            vistos.add(entrada.lower())
    return resultado


def generar_documento_tecnico(
    prd_markdown: str,
    preferencias: str,
    contexto: str,
    llm: BaseChatModel,
    fuentes_validas: list[str] | None = None,
    temas_sin_cobertura: list[str] | None = None,
) -> DocumentoTecnico:
    """Genera el documento técnico y lo corrige de forma determinista con lo recuperado.

    Descarta las fuentes que no están en `fuentes_validas`, añade a informacion_insuficiente
    los temas sin cobertura y, si no queda ninguna fuente ni información insuficiente, lo indica.
    La validación final vuelve a comprobar el resultado.
    """
    documento = _generar_estructurado(
        DOCUMENTO_TECNICO_PROMPT,
        {"prd": prd_markdown, "preferencias": preferencias, "contexto": contexto},
        DocumentoTecnico,
        llm,
        "documento técnico",
    )
    datos: dict[str, Any] = documento.model_dump()
    datos["fuentes"] = _filtrar_fuentes(datos["fuentes"], fuentes_validas)
    datos["informacion_insuficiente"] = _anadir_temas(
        datos["informacion_insuficiente"], temas_sin_cobertura or []
    )
    if not datos["fuentes"] and not datos["informacion_insuficiente"]:
        datos["informacion_insuficiente"].append(MENSAJE_SIN_FUENTES)
    try:
        return DocumentoTecnico.model_validate(datos)
    except ValidationError as error:
        logger.error(
            "El documento técnico no es válido tras ajustar fuentes y cobertura"
        )
        raise ErrorGeneracion(
            "El documento técnico no es válido tras ajustar sus fuentes: "
            f"{_resumir_errores(_describir_errores(error))}."
        ) from error
