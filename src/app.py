"""Interfaz Streamlit de SpecLab: chat único, máquina de estados de fases y documentos.

Python controla las fases: el modelo solo detecta en el chat si el usuario pide cambiar de fase
y Python decide si la transición está permitida y qué operaciones la acompañan.
"""

import logging
import os
import threading
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from html import escape
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

import streamlit as st
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from streamlit.delta_generator import DeltaGenerator
from streamlit.elements.lib.mutable_status_container import StatusContainer

import rag
from cadenas import (
    ErrorGeneracion,
    ErrorModelo,
    EventoBusqueda,
    EventoConversacion,
    EventoFuentes,
    EventoTexto,
    a_mensajes_langchain,
    actualizar_documento_tecnico,
    actualizar_prd,
    cerrar_respuesta,
    cerrar_resumen,
    crear_llm,
    detectar_fase,
    extraer_tecnologias,
    formatear_preferencias,
    formatear_referencias,
    formatear_resumen_cambios,
    generar_documento_tecnico,
    generar_prd,
    listar_modelos,
    presupuesto_contexto_rag,
    responder_conversacion_stream,
    resumir_etapa_stream,
)
from entorno import configurar_registro
from esquemas import DocumentoTecnico, ResumenCambios
from exportadores import documento_tecnico_a_markdown, historias_a_csv, prd_a_markdown
from fases import (
    FASE_FINALIZADO,
    FASE_PRODUCTO,
    FASE_TECNICA,
    MENSAJES_APERTURA,
    NOMBRES_FASE,
    estado_botones,
    mensaje_transicion_invalida,
    pasos_fases,
    transicion_valida,
)
from indexador import indexar
from prompts import DOCUMENTO_TECNICO_PROMPT
from rag import ErrorBaseDocumental

# Carga el .env de la raíz (lo hace entorno al importarse) y configura el registro una sola vez.
configurar_registro()
logger = logging.getLogger("app")

OPENAI_BASE_URL_DEFAULT = "https://api.openai.com/v1"
EMBEDDING_MODEL_DEFAULT = os.getenv(
    "EMBEDDINGS_MODEL", "text-embedding-3-small"
)
MODELOS = [m.strip() for m in os.getenv("VLLM_MODEL", "").split(",") if m.strip()]
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

st.set_page_config(page_title="101_SpecLab", page_icon="🧭", layout="wide")
st.title("101_SpecLab")
st.caption("Asistente para definir productos de software")

# Indicador de fases: discreto y legible en tema claro y oscuro (grises translúcidos y acento).
ESTILO_FASES = """<style>
.speclab-fases { font-size: 0.85rem; margin-top: 3.1rem; }
.speclab-fases p { margin: 0 0 0.5rem 0; font-size: 0.75rem; letter-spacing: 0.06em;
  text-transform: uppercase; opacity: 0.55; }
.speclab-fases ol { list-style: none; margin: 0; padding: 0; }
.speclab-fases li { position: relative; padding: 0 0 0.9rem 1.4rem; line-height: 1.2rem;
  opacity: 0.55; }
.speclab-fases li:last-child { padding-bottom: 0; }
.speclab-fases li:not(:last-child)::before { content: ""; position: absolute; left: 0.3rem;
  top: 1rem; bottom: 0.1rem; border-left: 1px solid rgba(128, 128, 128, 0.35); }
.speclab-fases .punto { position: absolute; left: 0; top: 0.3rem; width: 0.65rem;
  height: 0.65rem; border-radius: 50%; box-sizing: border-box;
  border: 1.5px solid rgba(128, 128, 128, 0.6); }
.speclab-fases li.hecha .punto { background: rgba(128, 128, 128, 0.6); }
.speclab-fases li.actual { opacity: 1; font-weight: 600; }
.speclab-fases li.actual .punto { background: #ff4b4b; border-color: #ff4b4b;
  box-shadow: 0 0 0 3px rgba(255, 75, 75, 0.18); }
</style>"""
# Altura en píxeles del contenedor del chat (desplazamiento propio).
ALTURA_CHAT = 560
MENSAJE_PRD_SIN_CAMBIOS = "`PRD.md` no tiene cambios desde la última versión generada."
MENSAJE_DOCUMENTO_SIN_CAMBIOS = (
    "`documento_tecnico.md` no tiene cambios desde la última versión generada."
)
# Mínimo de caracteres de documentación para que tenga sentido generar el documento técnico.
MIN_CARACTERES_CONTEXTO = 3000
MENSAJE_DOCUMENTO_ANTERIOR = (
    "Se habilita la última versión guardada de `documento_tecnico.md`, generada con un PRD "
    "anterior. Si quieres que refleje los cambios del PRD, pide volver a la fase técnica."
)
MENSAJE_DOCUMENTO_VIGENTE = (
    "Se habilita la última versión guardada de `documento_tecnico.md`."
)
MENSAJE_SIN_MODELO = (
    "Selecciona un modelo de chat disponible en la barra lateral"
)
MENSAJE_SIN_BASE = (
    "No se ha podido preparar la base documental: {motivo} Revisa la URL, la clave y el modelo "
    "de embeddings y vuelve a intentarlo."
)
MENSAJE_ERROR_INESPERADO = (
    "Ha ocurrido un error inesperado. Consulta el registro (logs/speclab.log) para ver el "
    "detalle. Tu mensaje no se ha guardado: vuelve a enviarlo."
)
MENSAJE_PRD_INESPERADO = (
    "Ha ocurrido un error inesperado al generar el PRD. Consulta el registro "
    "(logs/speclab.log). Se conserva la última versión válida."
)
ETIQUETAS_TEMA = {
    rag.TEMA_INTEGRACION: "Integración",
    rag.TEMA_TRANSVERSAL: "Requisitos transversales",
}
MENSAJE_DOCUMENTO_INESPERADO = (
    "Ha ocurrido un error inesperado al generar el documento técnico. Consulta el registro "
    "(logs/speclab.log). Se conserva la última versión válida."
)


@dataclass
class _EstadoIndexacion:
    cerrojo: threading.Lock = field(default_factory=threading.Lock)
    colecciones_listas: set[str] = field(default_factory=set)


@st.cache_resource
def _estado_indexacion() -> _EstadoIndexacion:
    """Estado compartido por todas las sesiones de este proceso de Streamlit."""
    return _EstadoIndexacion()


def asegurar_base_documental(reintentar: bool = False) -> bool:
    """Construye la colección aislada de esta sesión una vez.

    Si falla la indexación, conserva el aviso para que la pantalla inicial permita reintentarlo.
    """
    estado = st.session_state
    if estado.base_lista:
        return True
    if estado.aviso_base and not reintentar:
        return False
    nombre_coleccion = estado.coleccion_rag
    if not nombre_coleccion or not estado.api_base_url or not estado.api_key:
        estado.aviso_base = "Introduce la URL y la clave de OpenAI antes de indexar."
        return False
    indexacion = _estado_indexacion()
    with indexacion.cerrojo:
        if nombre_coleccion in indexacion.colecciones_listas:
            estado.base_lista, estado.aviso_base = True, None
            return True
        with st.status(
            "Conectando con OpenAI e indexando el corpus..."
        ) as progreso:
            try:
                indexar(
                    api_key=estado.api_key,
                    base_url=estado.api_base_url,
                    embedding_model=estado.embedding_model,
                    query_instruction="",
                    collection_name=nombre_coleccion,
                )
            except (RuntimeError, ErrorBaseDocumental) as error:
                logger.error(
                    "No se ha podido indexar el corpus automáticamente", exc_info=True
                )
                estado.aviso_base = str(error)
                progreso.update(
                    label="No se ha podido indexar el corpus", state="error"
                )
                return False
            except Exception as error:
                logger.exception("Error inesperado al indexar el corpus")
                estado.aviso_base = (
                    f"Error inesperado al indexar ({type(error).__name__})."
                )
                progreso.update(
                    label="No se ha podido indexar el corpus", state="error"
                )
                return False
            progreso.update(
                label="Base documental lista", state="complete", expanded=False
            )
        indexacion.colecciones_listas.add(nombre_coleccion)
    logger.info("Base documental creada para la sesión")
    estado.base_lista, estado.aviso_base = True, None
    return True


def iniciar_estado() -> None:
    """Inicializa la información que vive solo durante esta sesión de Streamlit."""
    valores = {
        "mensajes": [
            {
                "rol": "assistant",
                "contenido": "Soy SpecLab, tu asistente para definir productos de software. "
                "Cuéntame qué aplicación quieres crear.",
                "fase": FASE_PRODUCTO,
            }
        ],
        "fase": FASE_PRODUCTO,
        "preferencias_tecnicas": [],
        "cache_rag": {},
        "prd": None,
        "prd_markdown": None,
        "indice_prd": 0,
        "indice_documento": 0,
        "documento_tecnico": None,
        "documento_tecnico_markdown": None,
        "historias_csv": None,
        "fuentes_recuperadas": [],
        "ultima_recuperacion": None,
        "documento_tecnico_pendiente": False,
        "documento_tecnico_obsoleto": False,
        "prd_pendiente": False,
        "prd_actualizado": False,
        "documento_actualizado": False,
        "error": None,
        "mensaje_exito": None,
        "modelos_disponibles": [],
        "base_lista": False,
        "aviso_base": None,
        "api_base_url": None,
        "api_key": None,
        "embedding_model": None,
        "coleccion_rag": None,
        "id_sesion_rag": uuid4().hex,
        "motivo_sin_llm": None,
    }
    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)


def validar_url_openai(valor: str) -> str | None:
    """Acepta solo el endpoint HTTPS oficial para no enviar claves a hosts arbitrarios."""
    try:
        url = urlsplit(valor.strip())
        puerto = url.port
    except ValueError:
        return None
    if (
        url.scheme != "https"
        or url.hostname != "api.openai.com"
        or puerto is not None
        or url.username is not None
        or url.password is not None
        or url.query
        or url.fragment
        or url.path.rstrip("/") not in ("", "/v1")
    ):
        return None
    return "https://api.openai.com/v1"


def solicitar_credenciales_openai() -> bool:
    """Pide credenciales por sesión, indexa su colección y habilita el resto de la app."""
    estado = st.session_state
    if estado.base_lista and estado.api_base_url and estado.api_key:
        return True

    st.subheader("Conectar con OpenAI")
    st.write(
        "Introduce tus credenciales. Se usarán para indexar el corpus y, después, para el chat. "
        "La clave solo se mantiene en esta sesión."
    )
    with st.form("configuracion_openai"):
        url_ingresada = st.text_input(
            "OpenAI API URL",
            value=estado.api_base_url or OPENAI_BASE_URL_DEFAULT,
            key="openai_url_inicial",
        )
        clave_ingresada = st.text_input(
            "OpenAI API key",
            value=estado.api_key or "",
            type="password",
            key="openai_clave_inicial",
        )
        modelo_embeddings = st.text_input(
            "Embedding model",
            value=estado.embedding_model or EMBEDDING_MODEL_DEFAULT,
            key="openai_modelo_embeddings",
            help="Model ID used to create and search this session's Chroma collection.",
        )
        enviado = st.form_submit_button("Conectar e indexar")

    if enviado:
        url_validada = validar_url_openai(url_ingresada)
        if url_validada is None:
            st.error("Usa la URL oficial https://api.openai.com/v1.")
            return False
        if not clave_ingresada.strip():
            st.error("La clave de OpenAI no puede estar vacía.")
            return False
        if not modelo_embeddings.strip():
            st.error("Indica el ID del modelo de embeddings.")
            return False

        estado.api_base_url = url_validada
        estado.api_key = clave_ingresada.strip()
        estado.embedding_model = modelo_embeddings.strip()
        if not estado.coleccion_rag:
            estado.coleccion_rag = rag.nombre_coleccion_sesion(
                estado.id_sesion_rag
            )
        if asegurar_base_documental(reintentar=True):
            st.rerun()
        st.error(estado.aviso_base or "No se ha podido preparar la base documental.")
    elif estado.aviso_base:
        st.error(estado.aviso_base)
    return False


def estado_documento(documento: object, pendiente: bool, obsoleto: bool) -> str:
    """Describe el estado de un documento: sin generar, obsoleto, con cambios o generado."""
    if documento is None:
        return "Sin generar"
    if obsoleto:
        return "Obsoleto"
    if pendiente:
        return "Con cambios pendientes"
    return "Generado"


def motivo_sin_modelo() -> str:
    """Mensaje para mostrar cuando no hay cliente del modelo."""
    return st.session_state.get("motivo_sin_llm") or MENSAJE_SIN_MODELO


def agregar_mensaje_asistente(contenido: str, fase: str) -> None:
    """Añade un mensaje del asistente a la conversación, con la fase en la que se produce."""
    st.session_state.mensajes.append(
        {"rol": "assistant", "contenido": contenido, "fase": fase}
    )


def ultima_pregunta_asistente() -> str:
    """Último mensaje del asistente: la pregunta a la que responde el usuario."""
    return next(
        (
            mensaje["contenido"]
            for mensaje in reversed(st.session_state.mensajes)
            if mensaje["rol"] == "assistant"
        ),
        "",
    )


def configurar_barra_lateral(url: str, clave: str) -> BaseChatModel | None:
    """Muestra la configuración, el estado de la sesión y devuelve el cliente del modelo."""
    with st.sidebar:
        st.subheader("OpenAI")
        st.text_input("URL", value=url, disabled=True)
        st.text_input("API key", value=clave, type="password", disabled=True)
        if st.button("Consultar modelos"):
            try:
                st.session_state.modelos_disponibles = listar_modelos(url, clave)
            except ErrorModelo as error:
                logger.warning(
                    "No se han podido consultar los modelos: %s", error, exc_info=True
                )
                st.sidebar.error(str(error))
        opciones = list(
            dict.fromkeys([*MODELOS, *st.session_state.modelos_disponibles])
        )
        if opciones:
            modelo = st.selectbox("Modelo", opciones, key="modelo_seleccionado")
        else:
            modelo = st.text_input("Nombre del modelo", key="modelo_libre")
        temperatura = st.session_state.setdefault(
            "temperatura_aplicada", TEMPERATURE
        )
        with st.form("configuracion_temperatura"):
            temperatura_pendiente = st.slider(
                "Temperatura",
                0.0,
                1.0,
                temperatura,
                0.1,
                key="temperatura_pendiente",
                help="Ajusta el valor y aplícalo antes de iniciar la siguiente generación.",
            )
            aplicar_temperatura = st.form_submit_button("Aplicar temperatura")
        if aplicar_temperatura:
            st.session_state.temperatura_aplicada = temperatura_pendiente
            st.rerun()

        st.session_state.motivo_sin_llm = None
        llm: BaseChatModel | None = None
        try:
            llm = crear_llm(url, clave, modelo, temperatura)
        except ErrorModelo as error:
            logger.warning(
                "No se ha podido crear el cliente del modelo: %s", error, exc_info=True
            )
            st.warning(str(error))
            st.session_state.motivo_sin_llm = str(error)

        st.divider()
        st.subheader("Sesión")
        st.write(f"Fase actual: {NOMBRES_FASE[st.session_state.fase]}")
        st.write(f"Mensajes: {len(st.session_state.mensajes)}")
        st.write(
            "PRD: "
            + estado_documento(
                st.session_state.prd, st.session_state.prd_pendiente, False
            )
        )
        st.write(
            "Documento técnico: "
            + estado_documento(
                st.session_state.documento_tecnico,
                st.session_state.documento_tecnico_pendiente,
                st.session_state.documento_tecnico_obsoleto,
            )
        )
        if st.session_state.base_lista:
            st.write("Base documental: lista")
        else:
            st.write("Base documental: no disponible")
            if st.session_state.aviso_base:
                st.caption(st.session_state.aviso_base)
        st.caption("Los cambios de fase se piden en el chat.")

        st.divider()
        mostrar_acciones_documentos(llm, "barra")

        st.divider()
        if st.button("Reiniciar sesión"):
            logger.info("Sesión reiniciada por el usuario")
            for clave_estado in list(st.session_state.keys()):
                del st.session_state[clave_estado]
            iniciar_estado()
            st.rerun()
    return llm


def estado_botones_actual() -> dict[str, str]:
    """Estado de los botones según el estado guardado de la sesión."""
    return estado_botones(
        st.session_state.fase,
        st.session_state.prd is not None,
        st.session_state.documento_tecnico is not None,
        st.session_state.documento_tecnico_obsoleto,
    )


def mostrar_acciones_documentos(llm: BaseChatModel | None, sufijo: str) -> None:
    """Sección «Documentos» de la barra lateral: PRD, documento técnico y CSV para Jira."""
    st.subheader("Documentos")
    mostrar_boton_prd(llm, sufijo)
    mostrar_boton_documento(llm, sufijo)
    mostrar_boton_csv(sufijo)


def descarga_prd(etiqueta: str, clave: str) -> None:
    """Botón que descarga el PRD validado guardado."""
    st.download_button(
        etiqueta,
        data=st.session_state.prd_markdown or "",
        file_name="PRD.md",
        mime="text/markdown",
        icon=":material/download:",
        on_click="ignore",
        key=clave,
    )


def descarga_documento(etiqueta: str, clave: str) -> None:
    """Botón que descarga el documento técnico validado guardado."""
    st.download_button(
        etiqueta,
        data=st.session_state.documento_tecnico_markdown or "",
        file_name="documento_tecnico.md",
        mime="text/markdown",
        icon=":material/download:",
        on_click="ignore",
        key=clave,
    )


def mostrar_boton_prd(llm: BaseChatModel | None, sufijo: str) -> None:
    """Botón del PRD según la fase: generar (descarga), actualizar (regenera) o deshabilitado."""
    estado = estado_botones_actual()["prd"]
    if estado == "actualizar":
        if st.button(
            "Actualizar PRD", icon=":material/refresh:", key=f"prd_actualizar_{sufijo}"
        ):
            actualizar_prd_accion(llm)
        if st.session_state.prd_actualizado:
            descarga_prd("Descargar PRD.md", f"prd_descargar_actualizado_{sufijo}")
    elif estado == "generar":
        descarga_prd("Generar PRD", f"prd_generar_{sufijo}")
    else:
        ayuda = (
            "Se genera al pasar a la fase técnica"
            if st.session_state.fase == FASE_PRODUCTO
            else "No hay PRD generado"
        )
        st.button("Generar PRD", disabled=True, help=ayuda, key=f"prd_generar_{sufijo}")


def mostrar_boton_documento(llm: BaseChatModel | None, sufijo: str) -> None:
    """Botón del documento técnico según la fase y si está obsoleto o no existe."""
    estado = estado_botones_actual()["documento"]
    fase = st.session_state.fase
    if estado == "actualizar":
        if st.button(
            "Actualizar documento técnico",
            icon=":material/refresh:",
            key=f"documento_actualizar_{sufijo}",
        ):
            actualizar_documento_accion(llm)
        if st.session_state.documento_actualizado:
            descarga_documento(
                "Descargar documento_tecnico.md",
                f"documento_descargar_actualizado_{sufijo}",
            )
    elif estado == "generar":
        descarga_documento("Generar documento técnico", f"documento_generar_{sufijo}")
    else:
        if fase == FASE_PRODUCTO:
            ayuda = "Se genera al finalizar la fase técnica"
        elif fase == FASE_TECNICA:
            ayuda = "Se genera al dar por terminada la fase técnica"
        else:
            ayuda = "No hay documento técnico generado"
        st.button(
            "Generar documento técnico",
            disabled=True,
            help=ayuda,
            key=f"documento_generar_{sufijo}",
        )


def mostrar_boton_csv(sufijo: str) -> None:
    """Botón del CSV para Jira, activo solo en la fase finalizado."""
    activo = estado_botones_actual()["csv"] == "generar"
    st.download_button(
        "Generar CSV para Jira",
        data=(
            (st.session_state.historias_csv or "").encode("utf-8-sig")
            if activo
            else b""
        ),
        file_name="historias_usuario.csv",
        mime="text/csv",
        icon=":material/table_view:",
        disabled=not activo,
        help=None if activo else "Disponible en la fase Finalizado",
        on_click="ignore",
        key=f"csv_generar_{sufijo}",
    )


def mostrar_avisos() -> None:
    """Muestra el error y el aviso de éxito pendientes de la última acción."""
    if st.session_state.error:
        st.error(st.session_state.error)
        st.session_state.error = None
    if st.session_state.mensaje_exito:
        st.success(st.session_state.mensaje_exito)
        st.session_state.mensaje_exito = None


def mostrar_historial() -> DeltaGenerator:
    """Muestra la conversación en un contenedor con desplazamiento propio y lo devuelve.

    Así la página no se desplaza con el chat y el indicador de fase sigue a la vista. Los mensajes
    nuevos se dibujan dentro del mismo contenedor.
    """
    contenedor = st.container(height=ALTURA_CHAT, border=False)
    with contenedor:
        for mensaje in st.session_state.mensajes:
            with st.chat_message(mensaje["rol"]):
                st.markdown(mensaje["contenido"])
    return contenedor


def mostrar_indicador_fase() -> None:
    """Indicador discreto de la fase actual dentro de la secuencia de fases."""
    elementos = "".join(
        f'<li class="{estado}"><span class="punto"></span>{escape(nombre)}</li>'
        for nombre, estado in pasos_fases(st.session_state.fase)
    )
    st.html(
        f'{ESTILO_FASES}<div class="speclab-fases"><p>Fase</p><ol>{elementos}</ol></div>'
    )


def capturar_estado_turno() -> dict[str, Any]:
    """Guarda lo que un turno puede modificar, para deshacerlo si falla."""
    return {
        "fase": st.session_state.fase,
        "mensajes": len(st.session_state.mensajes),
        "preferencias": len(st.session_state.preferencias_tecnicas),
        "prd_pendiente": st.session_state.prd_pendiente,
        "documento_tecnico_pendiente": st.session_state.documento_tecnico_pendiente,
        "documento_tecnico_obsoleto": st.session_state.documento_tecnico_obsoleto,
    }


def restaurar_estado_turno(instantanea: dict[str, Any]) -> None:
    """Revierte los mensajes, preferencias, marcas y fase añadidos o cambiados en el turno."""
    del st.session_state.mensajes[instantanea["mensajes"] :]
    del st.session_state.preferencias_tecnicas[instantanea["preferencias"] :]
    st.session_state.fase = instantanea["fase"]
    st.session_state.prd_pendiente = instantanea["prd_pendiente"]
    st.session_state.documento_tecnico_pendiente = instantanea[
        "documento_tecnico_pendiente"
    ]
    st.session_state.documento_tecnico_obsoleto = instantanea[
        "documento_tecnico_obsoleto"
    ]


def texto_error(error: Exception, en_transicion: bool) -> str:
    """Texto de error para la interfaz, según si el turno era un cambio de fase."""
    if en_transicion:
        return (
            f"No se ha cambiado de fase. {error} Se conserva la última versión válida. "
            "Tu mensaje no se ha guardado: vuelve a enviarlo."
        )
    return f"{error} Tu mensaje no se ha guardado: vuelve a enviarlo."


def registrar_respuesta(
    fase: str, texto: str, pregunta_previa: str, respuesta: str
) -> None:
    """Añade la respuesta a un mensaje normal y aplica las marcas de cambios pendientes."""
    agregar_mensaje_asistente(respuesta, fase)
    if fase == FASE_PRODUCTO and st.session_state.prd is not None:
        st.session_state.prd_pendiente = True
    if fase == FASE_TECNICA:
        st.session_state.preferencias_tecnicas.append(
            {"pregunta": pregunta_previa, "respuesta": texto}
        )
        if st.session_state.documento_tecnico is not None:
            st.session_state.documento_tecnico_pendiente = True


def generar_prd_guardado(historial: list[BaseMessage], llm: BaseChatModel) -> None:
    """Genera el PRD o, si ya existe, lo actualiza con los mensajes nuevos. Si falla, lanza.

    La primera generación es completa. Después solo se aplican los cambios del plan; si el
    resultado no valida, la actualización regenera el PRD a partir de la versión anterior.
    """
    anterior = st.session_state.prd
    resumen: ResumenCambios | None = None
    if anterior is None:
        with st.spinner("Generando el PRD..."):
            prd = generar_prd(historial, llm)
    else:
        nuevos = a_mensajes_langchain(
            st.session_state.mensajes[st.session_state.indice_prd :]
        )
        with st.status("Identificando cambios...") as progreso:
            prd, resumen = actualizar_prd(
                anterior,
                nuevos,
                historial,
                llm,
                progreso=lambda texto: progreso.update(label=texto),
            )
            progreso.update(label="PRD actualizado", state="complete", expanded=False)
    prd_markdown = prd_a_markdown(prd)
    csv_historias = historias_a_csv(prd)
    st.session_state.prd = prd
    st.session_state.prd_markdown = prd_markdown
    st.session_state.historias_csv = csv_historias
    st.session_state.prd_pendiente = False
    hubo_cambios = resumen is None or resumen.hay_cambios()
    if st.session_state.documento_tecnico is not None and hubo_cambios:
        st.session_state.documento_tecnico_obsoleto = True
    if resumen is None:
        mensaje = "He generado `PRD.md`."
    elif not resumen.hay_cambios():
        mensaje = "`PRD.md` no cambia: no se ha detectado nada que modificar."
    else:
        mensaje = "He actualizado `PRD.md`.\n\n" + formatear_resumen_cambios(resumen)
    agregar_mensaje_asistente(mensaje, st.session_state.fase)
    # Tras el mensaje de confirmación: lo que llega después será lo nuevo en la próxima vez.
    st.session_state.indice_prd = len(st.session_state.mensajes)
    logger.info("PRD guardado: generado=%s", resumen is None)


def _consultas_tecnicas(
    prd_markdown: str, llm: BaseChatModel, estado: StatusContainer
) -> list[rag.ConsultaRAG]:
    """Extrae las tecnologías con el modelo y construye las consultas al corpus.

    Sin respaldo: si la extracción falla tras el reintento, el error sube, se muestra al
    usuario y no se cambia de fase.
    """
    estado.write("Identificando las tecnologías del producto...")
    extraidas = extraer_tecnologias(
        prd_markdown, st.session_state.preferencias_tecnicas, llm
    )
    consultas = rag.construir_consultas(extraidas)
    estado.write(
        f"Tecnologías: {', '.join(t.nombre for t in extraidas.tecnologias) or 'ninguna'}."
    )
    return consultas


def _ultima_recuperacion(recuperacion: rag.ResultadoRecuperacion) -> dict[str, Any]:
    """Datos de la última recuperación del corpus, guardados para mostrarlos en la interfaz."""
    return {
        "consultas": recuperacion.consultas,
        "nuevas": recuperacion.consultas_nuevas,
        "fragmentos": recuperacion.fragmentos,
        "reutilizadas": recuperacion.consultas_reutilizadas,
        "fuentes_por_tema": recuperacion.fuentes_por_tema,
        "temas_sin_cobertura": recuperacion.temas_sin_cobertura,
    }


def texto_documentos_consultados(
    fuentes_por_tema: dict[str, list[str]], temas_sin_cobertura: list[str]
) -> str:
    """Bloque del mensaje de generación: los ficheros consultados para cada tecnología y tema."""
    sin_cobertura = set(temas_sin_cobertura)
    lineas: list[str] = []
    for tema, ficheros in fuentes_por_tema.items():
        etiqueta = ETIQUETAS_TEMA.get(tema, tema)
        if tema in sin_cobertura or not ficheros:
            detalle = "sin información específica en el corpus"
        else:
            detalle = ", ".join(f"`{fichero}`" for fichero in ficheros)
        lineas.append(f"- **{etiqueta}:** {detalle}")
    return "\n\n**Documentos consultados por tecnología:**\n" + "\n".join(lineas)


def generar_documento_guardado(llm: BaseChatModel) -> None:
    """Genera el documento técnico o, si ya existe, lo actualiza con los mensajes nuevos.

    La extracción, las consultas, el presupuesto y la recuperación del corpus son las mismas en
    ambos casos; las búsquedas repetidas salen de la caché. La primera generación es completa.
    Después solo se aplican los cambios del plan (ver actualizar_documento_tecnico). Si falla,
    lanza.
    """
    prd_markdown = str(st.session_state.prd_markdown or "")
    preferencias = formatear_preferencias(st.session_state.preferencias_tecnicas)
    anterior: DocumentoTecnico | None = st.session_state.documento_tecnico
    if not asegurar_base_documental(reintentar=True):
        raise ErrorBaseDocumental(
            MENSAJE_SIN_BASE.format(motivo=st.session_state.aviso_base or "")
        )
    etiqueta = (
        "Generando el documento técnico..."
        if anterior is None
        else "Actualizando el documento técnico..."
    )
    with st.status(etiqueta, expanded=True) as estado:
        consultas = _consultas_tecnicas(prd_markdown, llm, estado)
        prompt_fijo = "\n".join(
            str(m.content)
            for m in DOCUMENTO_TECNICO_PROMPT.format_messages(
                prd=prd_markdown, preferencias=preferencias, contexto=""
            )
        )
        max_caracteres, ventana = presupuesto_contexto_rag(prompt_fijo, llm)
        if max_caracteres < MIN_CARACTERES_CONTEXTO:
            raise ErrorGeneracion(
                f"El PRD y las preferencias ocupan casi toda la ventana de contexto del modelo "
                f"({ventana} tokens) y no queda espacio para la documentación del corpus. "
                "Aumenta --max-model-len en vLLM o ajusta VLLM_RESERVA_SALIDA."
            )
        estado.write(f"Consultando el corpus ({len(consultas)} consultas)...")
        recuperacion = rag.recuperar_contexto(
            consultas,
            api_key=st.session_state.api_key,
            cache=st.session_state.cache_rag,
            max_caracteres=max_caracteres,
            base_url=st.session_state.api_base_url,
            embedding_model=st.session_state.embedding_model,
            query_instruction="",
            collection_name=st.session_state.coleccion_rag,
        )
        estado.write(
            f"Contexto: {recuperacion.fragmentos} fragmentos de {len(recuperacion.fuentes)} "
            f"ficheros del corpus dentro de una ventana de {ventana} tokens."
        )
        resumen: ResumenCambios | None = None
        if anterior is None:
            estado.write("Redactando el documento técnico...")
            documento = generar_documento_tecnico(
                prd_markdown,
                preferencias,
                recuperacion.contexto,
                llm,
                fuentes_validas=recuperacion.fuentes,
                temas_sin_cobertura=recuperacion.temas_sin_cobertura,
            )
        else:
            nuevos = a_mensajes_langchain(
                st.session_state.mensajes[st.session_state.indice_documento :]
            )
            documento, resumen = actualizar_documento_tecnico(
                anterior,
                nuevos,
                prd_markdown,
                preferencias,
                recuperacion.contexto,
                llm,
                recuperacion.fuentes,
                recuperacion.temas_sin_cobertura,
                progreso=lambda texto: estado.update(label=texto),
            )
        markdown = documento_tecnico_a_markdown(documento)
        estado.update(
            label="Documento técnico generado", state="complete", expanded=False
        )
    st.session_state.documento_tecnico = documento
    st.session_state.documento_tecnico_markdown = markdown
    st.session_state.fuentes_recuperadas = recuperacion.fuentes
    st.session_state.ultima_recuperacion = _ultima_recuperacion(recuperacion)
    st.session_state.documento_tecnico_pendiente = False
    st.session_state.documento_tecnico_obsoleto = False
    if resumen is None:
        mensaje = "He generado `documento_tecnico.md`."
    elif not resumen.hay_cambios():
        mensaje = (
            "`documento_tecnico.md` no cambia: no se ha detectado nada que modificar."
        )
    else:
        mensaje = (
            "He actualizado `documento_tecnico.md`.\n\n"
            + formatear_resumen_cambios(resumen, "el documento técnico")
        )
    mensaje += texto_documentos_consultados(
        recuperacion.fuentes_por_tema, recuperacion.temas_sin_cobertura
    )
    agregar_mensaje_asistente(mensaje, st.session_state.fase)
    # Tras el mensaje de confirmación: lo que llega después será lo nuevo en la próxima vez.
    st.session_state.indice_documento = len(st.session_state.mensajes)
    logger.info("Documento técnico guardado: generado=%s", resumen is None)


def ejecutar_accion(
    accion: Callable[[], None], titulo: str, mensaje_inesperado: str
) -> bool:
    """Ejecuta una acción de documento; si falla, muestra el error y conserva la versión previa."""
    try:
        accion()
    except (ErrorModelo, ErrorGeneracion, ErrorBaseDocumental) as error:
        logger.warning(
            "No se ha completado una acción de documento: %s", error, exc_info=True
        )
        st.session_state.error = (
            f"{titulo} {error} Se conserva la última versión válida."
        )
        return False
    except Exception:
        logger.exception("Error inesperado en una acción de documento")
        st.session_state.error = mensaje_inesperado
        return False
    return True


def actualizar_prd_accion(llm: BaseChatModel | None) -> None:
    """Botón «Actualizar PRD»: regenera el PRD con la conversación actual."""
    if llm is None:
        logger.warning("PRD no actualizado: no hay cliente del modelo configurado")
        st.session_state.error = motivo_sin_modelo()
        st.rerun()
        return
    historial = a_mensajes_langchain(st.session_state.mensajes)
    exito = ejecutar_accion(
        lambda: generar_prd_guardado(historial, llm),
        "No se ha generado el PRD.",
        MENSAJE_PRD_INESPERADO,
    )
    if exito:
        st.session_state.prd_actualizado = True
    # Fuera del try de ejecutar_accion: st.rerun() lanza una excepción interna de Streamlit.
    st.rerun()


def actualizar_documento_accion(llm: BaseChatModel | None) -> None:
    """Botón «Actualizar documento técnico»: extracción, corpus y generación de nuevo."""
    if llm is None:
        logger.warning(
            "Documento técnico no actualizado: no hay cliente del modelo configurado"
        )
        st.session_state.error = motivo_sin_modelo()
        st.rerun()
        return
    exito = ejecutar_accion(
        lambda: generar_documento_guardado(llm),
        "No se ha generado el documento técnico.",
        MENSAJE_DOCUMENTO_INESPERADO,
    )
    if exito:
        st.session_state.documento_actualizado = True
    # Fuera del try de ejecutar_accion: st.rerun() lanza una excepción interna de Streamlit.
    st.rerun()


def texto_de_stream(resultado: object) -> str:
    """Normaliza el resultado de st.write_stream (texto o lista de trozos) a un único texto."""
    if isinstance(resultado, str):
        return resultado
    if isinstance(resultado, list | tuple):
        return "".join(str(parte) for parte in resultado)
    return str(resultado)


def mostrar_respuesta_stream(flujo: Iterator[str]) -> str:
    """Escribe la respuesta del asistente conforme llega y devuelve el texto completo."""
    with st.chat_message("assistant"):
        return texto_de_stream(st.write_stream(flujo))


def mostrar_respuesta_conversacion(flujo: Iterator[EventoConversacion]) -> str:
    """Escribe la respuesta conforme llega, muestra las búsquedas al corpus y añade las fuentes.

    Devuelve el texto final, con el bloque de fuentes si se consultó el corpus; es lo que se guarda
    en el historial. Las búsquedas se muestran encima del texto.
    """
    acumulado = ""
    referencias: list[tuple[str, list[str]]] = []
    with st.chat_message("assistant"):
        contenedor_busquedas = st.container()
        marcador = st.empty()
        for evento in flujo:
            if isinstance(evento, EventoTexto):
                acumulado += evento.texto
                marcador.markdown(acumulado + " ▌")
            elif isinstance(evento, EventoBusqueda):
                with contenedor_busquedas:
                    st.caption(f"Consultando el corpus: {evento.consulta}")
            elif isinstance(evento, EventoFuentes):
                referencias = evento.referencias
        texto_final = cerrar_respuesta(acumulado) + formatear_referencias(referencias)
        marcador.markdown(texto_final)
    return texto_final


def mostrar_resumen_stream(
    origen: str, destino: str, historial: list[BaseMessage], llm: BaseChatModel
) -> str:
    """Muestra en streaming el resumen de la etapa que se deja y devuelve el texto limpio."""
    flujo = resumir_etapa_stream(
        historial, NOMBRES_FASE[origen], NOMBRES_FASE[destino], llm
    )
    return cerrar_resumen(mostrar_respuesta_stream(flujo))


def aplicar_transicion(
    origen: str, destino: str, historial: list[BaseMessage], llm: BaseChatModel
) -> None:
    """Aplica una transición válida: resumen, generación si corresponde y cambio de fase.

    Si la generación falla, la excepción sale hacia procesar_mensaje, que revierte el turno y
    la fase no cambia.
    """
    resumen = mostrar_resumen_stream(origen, destino, historial, llm)
    agregar_mensaje_asistente(resumen, origen)

    if (origen, destino) == (FASE_PRODUCTO, FASE_TECNICA):
        if st.session_state.prd is None or st.session_state.prd_pendiente:
            generar_prd_guardado(historial, llm)
        else:
            agregar_mensaje_asistente(MENSAJE_PRD_SIN_CAMBIOS, origen)
    elif (origen, destino) == (FASE_TECNICA, FASE_FINALIZADO):
        if (
            st.session_state.documento_tecnico is None
            or st.session_state.documento_tecnico_pendiente
            or st.session_state.documento_tecnico_obsoleto
        ):
            generar_documento_guardado(llm)
        else:
            agregar_mensaje_asistente(MENSAJE_DOCUMENTO_SIN_CAMBIOS, origen)
    elif (origen, destino) == (FASE_FINALIZADO, FASE_PRODUCTO):
        st.session_state.documento_tecnico_obsoleto = True
    elif (origen, destino) == (FASE_PRODUCTO, FASE_FINALIZADO):
        # Salto directo: se guarda el PRD con los cambios (si los hay) y se habilita la última
        # versión guardada del documento técnico, sin regenerarlo.
        if st.session_state.prd is None or st.session_state.prd_pendiente:
            generar_prd_guardado(historial, llm)
        else:
            agregar_mensaje_asistente(MENSAJE_PRD_SIN_CAMBIOS, origen)
        agregar_mensaje_asistente(
            (
                MENSAJE_DOCUMENTO_ANTERIOR
                if st.session_state.documento_tecnico_obsoleto
                else MENSAJE_DOCUMENTO_VIGENTE
            ),
            origen,
        )

    if origen == FASE_PRODUCTO:
        st.session_state.prd_actualizado = False
    if origen == FASE_TECNICA:
        st.session_state.documento_actualizado = False
    st.session_state.fase = destino
    agregar_mensaje_asistente(MENSAJES_APERTURA[destino], destino)
    logger.info("Transición de fase aplicada: %s -> %s", origen, destino)


def procesar_transicion(
    origen: str, destino: str, historial: list[BaseMessage], llm: BaseChatModel
) -> None:
    """Valida la transición pedida por el usuario y, si está permitida, la aplica."""
    hay_documento = st.session_state.documento_tecnico is not None
    if not transicion_valida(origen, destino, hay_documento):
        logger.info("Transición no permitida: %s -> %s", origen, destino)
        agregar_mensaje_asistente(mensaje_transicion_invalida(origen, destino), origen)
        return
    aplicar_transicion(origen, destino, historial, llm)


def procesar_mensaje(
    texto: str, llm: BaseChatModel | None, contenedor: DeltaGenerator
) -> None:
    """Procesa un mensaje del usuario; si el turno falla, revierte todo y guarda el error.

    El mensaje del usuario, la respuesta y el resumen de etapa se dibujan dentro de contenedor.
    """
    if llm is None:
        logger.warning("Mensaje descartado: no hay cliente del modelo configurado")
        st.session_state.error = motivo_sin_modelo()
        st.rerun()
        return
    fase = st.session_state.fase
    historial = a_mensajes_langchain(st.session_state.mensajes)
    pregunta_previa = ultima_pregunta_asistente()
    instantanea = capturar_estado_turno()
    st.session_state.mensajes.append({"rol": "user", "contenido": texto, "fase": fase})
    en_transicion = False
    with contenedor:
        with st.chat_message("user"):
            st.markdown(texto)
        try:
            with st.spinner("Pensando..."):
                destino = detectar_fase(texto, historial, fase, llm)
            if destino == "ninguna":
                flujo = responder_conversacion_stream(
                    texto,
                    historial,
                    fase,
                    llm,
                    cache=st.session_state.cache_rag,
                    api_key=st.session_state.api_key,
                    base_url=st.session_state.api_base_url,
                    embedding_model=st.session_state.embedding_model,
                    query_instruction="",
                    collection_name=st.session_state.coleccion_rag,
                )
                respuesta = mostrar_respuesta_conversacion(flujo)
                registrar_respuesta(fase, texto, pregunta_previa, respuesta)
            else:
                en_transicion = True
                procesar_transicion(fase, destino, historial, llm)
        except (ErrorModelo, ErrorGeneracion, ErrorBaseDocumental) as error:
            logger.warning(
                "Turno no aplicado (fase %s): %s", fase, error, exc_info=True
            )
            restaurar_estado_turno(instantanea)
            st.session_state.error = texto_error(error, en_transicion)
        except Exception:
            logger.exception("Error inesperado al procesar el mensaje (fase %s)", fase)
            restaurar_estado_turno(instantanea)
            st.session_state.error = MENSAJE_ERROR_INESPERADO
    # Fuera de los try y del contenedor: st.rerun() lanza una excepción interna de Streamlit.
    st.rerun()


def mostrar_recuperacion(ultima: dict[str, Any] | None) -> None:
    """Detalle de la última recuperación del corpus: consultas, fuentes por tema y cobertura."""
    if ultima is None:
        st.write("Todavía no se ha consultado el corpus.")
        return
    st.write(
        f"Consultas nuevas: {ultima['nuevas']}. "
        f"Reutilizadas de la caché: {ultima['reutilizadas']}. "
        f"Fragmentos en el contexto: {ultima['fragmentos']}."
    )
    st.markdown("**Consultas**")
    st.markdown("\n".join(f"- {consulta}" for consulta in ultima["consultas"]))
    st.markdown("**Fuentes por tema**")
    lineas = []
    for tema, fuentes in ultima["fuentes_por_tema"].items():
        etiqueta = tema or "requisitos transversales"
        lineas.append(f"- {etiqueta}: {', '.join(fuentes) or 'ninguna'}")
    st.markdown("\n".join(lineas) or "- Ninguna.")
    st.markdown("**Temas sin cobertura**")
    sin_cobertura = ultima["temas_sin_cobertura"]
    st.markdown("\n".join(f"- {tema}" for tema in sin_cobertura) or "- Ninguno.")


def mostrar_pestana_prd(llm: BaseChatModel | None) -> None:
    """Pestaña con el PRD, sus botones y el aviso de cambios pendientes."""
    if st.session_state.prd_markdown is None:
        st.info("Todavía no hay PRD. Se genera al pasar a la fase técnica.")
    elif st.session_state.prd_pendiente:
        st.warning("Hay mensajes posteriores no incorporados; pulsa «Actualizar PRD».")
    mostrar_boton_prd(llm, "pestana_prd")
    mostrar_boton_csv("pestana_prd")
    if st.session_state.prd_markdown is not None:
        st.markdown(st.session_state.prd_markdown)


def mostrar_pestana_documento(llm: BaseChatModel | None) -> None:
    """Pestaña con el documento técnico, sus botones y el detalle de la recuperación."""
    if st.session_state.documento_tecnico_markdown is None:
        st.info(
            "Todavía no hay documento técnico. Se genera al dar por terminada la fase técnica."
        )
    elif st.session_state.documento_tecnico_obsoleto:
        st.warning(
            "El PRD ha cambiado desde la última versión del documento técnico. Pasa por la fase "
            "técnica y dalo por terminado para regenerarlo."
        )
    elif st.session_state.documento_tecnico_pendiente:
        st.warning(
            "El documento técnico no incorpora los cambios recientes; pulsa «Actualizar "
            "documento técnico»."
        )
    mostrar_boton_documento(llm, "pestana_documento")
    with st.expander("Recuperación del corpus"):
        mostrar_recuperacion(st.session_state.ultima_recuperacion)
    if st.session_state.documento_tecnico_markdown is not None:
        st.markdown(st.session_state.documento_tecnico_markdown)


iniciar_estado()
if not solicitar_credenciales_openai():
    st.stop()

# Zona fija para mensajes que aparecen solo en algunas ejecuciones (indexación y avisos). Al ser
# siempre el mismo contenedor, los elementos de debajo conservan su posición entre ejecuciones y
# Streamlit no deja copias atenuadas de las pestañas mientras responde el modelo.
zona_superior = st.container()
with zona_superior:
    asegurar_base_documental()
llm = configurar_barra_lateral(
    st.session_state.api_base_url, st.session_state.api_key
)
with zona_superior:
    mostrar_avisos()
columna_principal, columna_flujo = st.columns([5, 1], gap="large")
with columna_principal:
    pestana_conversacion, pestana_prd, pestana_documento = st.tabs(
        ["Conversación", "PRD", "Documento técnico"]
    )
    with pestana_conversacion:
        contenedor_chat = mostrar_historial()
    with pestana_prd:
        mostrar_pestana_prd(llm)
    with pestana_documento:
        mostrar_pestana_documento(llm)
with columna_flujo:
    mostrar_indicador_fase()
# El chat va fuera de las pestañas para que quede fijo en la parte inferior.
if texto := st.chat_input("Escribe tu mensaje"):
    procesar_mensaje(texto, llm, contenedor_chat)
