"""Recuperación selectiva de fragmentos de documentación técnica desde ChromaDB.

Solo se usa al generar el documento técnico, nunca en cada mensaje de la conversación. Las
tecnologías y sus consultas las decide una cadena del LLM con salida estructurada
(cadenas.extraer_tecnologias). Este módulo solo busca y agrupa los resultados por tema: no usa
modelos de lenguaje ni contiene listas de tecnologías. Los Markdown del corpus se indexan como
fragmentos con su procedencia (ver indexador.py).
"""

import copy
import hashlib
import logging
import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb
import openai
from chromadb.config import Settings
from chromadb.errors import NotFoundError
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from entorno import (
    cliente_http,
    cliente_http_async,
    es_error_certificado,
    problema_certificado,
    ruta_proyecto,
)
from esquemas import TecnologiasExtraidas

logger = logging.getLogger(__name__)

CHROMA_DB_PATH = ruta_proyecto(os.getenv("CHROMA_DB_PATH", "chroma_db"))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "speclab")
SEARCH_K = int(os.getenv("SEARCH_K", "4"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "16"))
EMBEDDINGS_BASE_URL = os.getenv("EMBEDDINGS_BASE_URL", "http://localhost:8080/v1")
EMBEDDINGS_API_KEY = os.getenv("EMBEDDINGS_API_KEY", "EMPTY")
EMBEDDINGS_MODEL = os.getenv("EMBEDDINGS_MODEL", "Qwen/Qwen3-Embedding-8B")
EMBEDDINGS_QUERY_INSTRUCTION = os.getenv(
    "EMBEDDINGS_QUERY_INSTRUCTION",
    "Given a technical question about software, retrieve the reference documents that answer it",
)
RAG_UMBRAL_COBERTURA = float(os.getenv("RAG_UMBRAL_COBERTURA", "0.5"))
RAG_MAX_CONSULTAS = int(os.getenv("RAG_MAX_CONSULTAS", "24"))
RAG_MAX_FRAGMENTOS = int(os.getenv("RAG_MAX_FRAGMENTOS", "40"))

TEMA_INTEGRACION = "integración"
TEMA_TRANSVERSAL = ""

MENSAJE_CERTIFICADO = (
    "No se ha podido verificar el certificado HTTPS del servidor de embeddings. Indica el "
    "certificado CA en SSL_CERT_FILE dentro de .env y reinicia la aplicación."
)

CONSULTA_FINAL = (
    "Requisitos no funcionales, seguridad y decisiones técnicas para el producto"
)


class ErrorBaseDocumental(Exception):
    """Error de la base documental o del servidor de embeddings, con mensaje en español."""


@dataclass(frozen=True)
class ConsultaRAG:
    """Consulta de búsqueda y el tema al que atiende.

    El tema es el nombre de la tecnología, «integración» para las consultas de integración y
    vacío para la consulta transversal.
    """

    tema: str
    texto: str


@dataclass
class ResultadoRecuperacion:
    """Contexto recuperado, sus fuentes, los fragmentos usados, las consultas y la cobertura.

    `fuentes` son los ficheros distintos que aparecen en el contexto; `fragmentos` el número de
    fragmentos enviados. `fuentes_por_tema` lista los ficheros distintos recuperados por tema.
    """

    contexto: str
    fuentes: list[str]
    fragmentos: int
    consultas: list[str]
    temas_sin_cobertura: list[str]
    fuentes_por_tema: dict[str, list[str]]
    consultas_nuevas: int
    consultas_reutilizadas: int


@dataclass
class _Buscador:
    """Ejecuta búsquedas con caché y cuenta las nuevas y las reutilizadas.

    El cliente de embeddings solo se crea cuando hace falta una búsqueda que no está en caché.
    """

    api_key: str | None
    limite: int
    cache: dict[str, list[Document]] | None
    coleccion_id: str
    base_url: str | None = None
    embedding_model: str | None = None
    query_instruction: str | None = None
    collection_name: str = COLLECTION_NAME
    buscable: Chroma | None = None
    nuevas: int = 0
    reutilizadas: int = 0

    def buscar(self, texto: str, fuente: str | None = None) -> list[Document]:
        """Busca `texto`; si se indica `fuente`, solo entre los fragmentos de ese fichero."""
        filtro = {"fuente": fuente} if fuente is not None else None
        clave_texto = texto if fuente is None else f"{fuente}|{texto}"
        clave = clave_cache(self.coleccion_id, self.limite, clave_texto)
        if self.cache is not None and clave in self.cache:
            self.reutilizadas += 1
            return copiar_documentos(self.cache[clave])
        if self.buscable is None:
            self.buscable = abrir_coleccion(
                self.api_key,
                base_url=self.base_url,
                embedding_model=self.embedding_model,
                query_instruction=self.query_instruction,
                collection_name=self.collection_name,
            )
        self.nuevas += 1
        documentos = _buscar(
            self.buscable, texto, self.limite, filtro, base_url=self.base_url
        )
        if self.cache is not None:
            self.cache[clave] = copiar_documentos(documentos)
        return documentos


class EmbeddingsQwen(OpenAIEmbeddings):
    """Embeddings de Qwen3-Embedding servidos por TEI mediante la ruta OpenAI compatible.

    Qwen3-Embedding pide una instrucción delante de cada consulta, con el formato
    «Instruct: <instrucción>» seguido de «Query:» y el texto. Los documentos se indexan sin
    instrucción, así que solo las consultas (`embed_query`) la reciben.
    """

    instruccion_consulta: str = ""

    def _con_instruccion(self, texto: str) -> str:
        """Antepone la instrucción de consulta si está configurada."""
        if not self.instruccion_consulta:
            return texto
        return f"Instruct: {self.instruccion_consulta}\nQuery:{texto}"

    def embed_query(self, text: str) -> list[float]:
        """Calcula el embedding de una consulta con la instrucción de Qwen3-Embedding."""
        return super().embed_query(self._con_instruccion(text))

    async def aembed_query(self, text: str) -> list[float]:
        """Versión asíncrona de `embed_query`."""
        return await super().aembed_query(self._con_instruccion(text))


def crear_embeddings(
    api_key: str | None = None,
    *,
    base_url: str | None = None,
    embedding_model: str | None = None,
    query_instruction: str | None = None,
) -> EmbeddingsQwen:
    """Crea el cliente de embeddings del servidor TEI.

    `check_embedding_ctx_length=False` envía texto y no tokens de tiktoken, que TEI no acepta.
    """
    problema = problema_certificado()
    if problema:
        logger.error("Certificado CA no válido para los embeddings: %s", problema)
        raise ErrorBaseDocumental(problema)
    return EmbeddingsQwen(
        base_url=(base_url or EMBEDDINGS_BASE_URL).strip(),
        api_key=(api_key or EMBEDDINGS_API_KEY).strip() or "EMPTY",
        model=embedding_model or EMBEDDINGS_MODEL,
        check_embedding_ctx_length=False,
        chunk_size=BATCH_SIZE,
        max_retries=1,
        timeout=120,
        instruccion_consulta=(
            EMBEDDINGS_QUERY_INSTRUCTION
            if query_instruction is None
            else query_instruction
        ),
        http_client=cliente_http(),
        http_async_client=cliente_http_async(),
    )


def crear_cliente_chroma() -> chromadb.ClientAPI:
    """Abre la base vectorial persistida en CHROMA_DB_PATH, sin telemetría."""
    return chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH),
        settings=Settings(anonymized_telemetry=False),
    )


def existe_base(collection_name: str | None = None) -> bool:
    """Indica si existe la colección documental en fragmentos con al menos un registro."""
    if not CHROMA_DB_PATH.is_dir():
        return False
    try:
        coleccion = crear_cliente_chroma().get_collection(
            collection_name or COLLECTION_NAME
        )
    except NotFoundError:
        return False
    if coleccion.count() == 0:
        return False
    # Una base creada con el formato anterior (un documento por fichero, sin id_fragmento) no
    # sirve: se trata como inexistente para que se vuelva a indexar en fragmentos.
    muestra = coleccion.get(limit=1, include=["metadatas"])["metadatas"] or [{}]
    if "id_fragmento" not in (muestra[0] or {}):
        logger.warning("La base documental tiene un formato antiguo (sin fragmentos)")
        return False
    return True


def nombre_coleccion_sesion(session_id: str) -> str:
    """Nombre de colección Chroma estable y aislado para una sesión de Streamlit."""
    sufijo = hashlib.sha256(session_id.encode()).hexdigest()[:24]
    return f"speclab_{sufijo}"


def abrir_coleccion(
    api_key: str | None = None,
    con_embeddings: bool = True,
    *,
    base_url: str | None = None,
    embedding_model: str | None = None,
    query_instruction: str | None = None,
    collection_name: str | None = None,
) -> Chroma:
    """Devuelve el almacén vectorial de la colección; falla si la base no está indexada.

    Con `con_embeddings=False` no se crea el cliente de embeddings: sirve para leer metadatos e
    id sin ninguna petición al servidor TEI. Esa forma no puede buscar.
    """
    nombre = collection_name or COLLECTION_NAME
    if not existe_base(nombre):
        mensaje = "No hay base documental. Ejecuta desde la raíz: uv run python src/indexador.py"
        logger.error(mensaje)
        raise ErrorBaseDocumental(mensaje)
    return Chroma(
        client=crear_cliente_chroma(),
        collection_name=nombre,
        embedding_function=(
            crear_embeddings(
                api_key,
                base_url=base_url,
                embedding_model=embedding_model,
                query_instruction=query_instruction,
            )
            if con_embeddings
            else None
        ),
    )


def id_coleccion(coleccion: Chroma) -> str:
    """Id interno de la colección abierta; si no está disponible, el nombre configurado.

    Al reindexar, la colección se recrea con otro id, así que las claves de caché anteriores
    dejan de coincidir.
    """
    try:
        identificador = str(coleccion._collection.id)  # noqa: SLF001
    except AttributeError:
        logger.warning(
            "No se ha podido leer el id de la colección; se usa su nombre (%s) en la caché",
            COLLECTION_NAME,
            exc_info=True,
        )
        return COLLECTION_NAME
    return identificador


def clave_cache(coleccion_id: str, k: int, texto: str) -> str:
    """Clave de la caché de una consulta: colección, número de resultados y texto normalizado."""
    return hashlib.sha256(f"{coleccion_id}|{k}|{texto.strip()}".encode()).hexdigest()


def copiar_documentos(documentos: list[Document]) -> list[Document]:
    """Copias independientes de los documentos, con la metadata copiada en profundidad."""
    return [
        Document(
            page_content=documento.page_content,
            metadata=copy.deepcopy(documento.metadata),
        )
        for documento in documentos
    ]


def _enumerar(elementos: list[str]) -> str:
    """Une los elementos con comas y «y» antes del último."""
    if len(elementos) == 1:
        return elementos[0]
    return f"{', '.join(elementos[:-1])} y {elementos[-1]}"


def _recortar_por_turnos[T](grupos: list[list[T]], limite: int) -> list[list[T]]:
    """Elige hasta `limite` elementos por turnos: primero el primero de cada grupo, luego el resto.

    Cada grupo conserva el orden original de sus elementos.
    """
    elegidos: list[set[int]] = [set() for _ in grupos]
    total = 0
    profundidad = max((len(grupo) for grupo in grupos), default=0)
    for posicion in range(profundidad):
        for indice, grupo in enumerate(grupos):
            if total < limite and posicion < len(grupo):
                elegidos[indice].add(posicion)
                total += 1
    return [
        [
            elemento
            for posicion, elemento in enumerate(grupo)
            if posicion in elegidos[indice]
        ]
        for indice, grupo in enumerate(grupos)
    ]


def construir_consultas(extraidas: TecnologiasExtraidas) -> list[ConsultaRAG]:
    """Convierte las tecnologías extraídas por el LLM en consultas de búsqueda (sin LLM).

    Se incluyen todas las consultas de cada tecnología, luego las de integración y siempre la
    transversal final. Cada tecnología conserva siempre su primera consulta, aunque haya muchas;
    RAG_MAX_CONSULTAS solo limita las consultas adicionales (segunda, tercera... de cada
    tecnología e integraciones extra), que se reparten por turnos.
    """
    grupos = [
        [ConsultaRAG(tecnologia.nombre, consulta) for consulta in tecnologia.consultas]
        for tecnologia in extraidas.tecnologias
    ]
    textos_integracion = list(extraidas.integraciones)
    if not textos_integracion and len(extraidas.tecnologias) >= 2:
        nombres = _enumerar([tecnologia.nombre for tecnologia in extraidas.tecnologias])
        textos_integracion = [f"Cómo integrar {nombres} en una misma aplicación"]
    integraciones = [
        ConsultaRAG(TEMA_INTEGRACION, texto) for texto in textos_integracion
    ]
    final = ConsultaRAG(TEMA_TRANSVERSAL, CONSULTA_FINAL)

    reservada = integraciones[:1]
    # Garantiza una consulta por tecnología: el presupuesto nunca baja de su número.
    presupuesto = max(RAG_MAX_CONSULTAS - 1 - len(reservada), len(grupos))
    tecnicas = _recortar_por_turnos(grupos, presupuesto)
    usadas = sum(len(grupo) for grupo in tecnicas)
    extra = integraciones[len(reservada) :][: max(presupuesto - usadas, 0)]
    total = sum(len(grupo) for grupo in grupos)
    if usadas < total:
        logger.info(
            "Consultas por tecnología recortadas por turnos: %d de %d (máximo %d)",
            usadas,
            total,
            RAG_MAX_CONSULTAS,
        )
    return [
        *[consulta for grupo in tecnicas for consulta in grupo],
        *reservada,
        *extra,
        final,
    ]


def _normalizar(texto: str) -> str:
    """Pasa a minúsculas y sin tildes, con solo letras y dígitos separados por espacios."""
    descompuesto = unicodedata.normalize("NFKD", texto.lower())
    sin_tildes = "".join(
        caracter for caracter in descompuesto if not unicodedata.combining(caracter)
    )
    return " ".join(re.findall(r"[^\W_]+", sin_tildes))


def coincide_nombre(tema: str, metadatos: dict) -> bool:
    """Indica si el nombre del tema coincide con el título o el nombre de fichero de un documento.

    Compara palabras completas sin tildes ni mayúsculas, y también la forma compacta sin
    separadores (para nombres escritos con o sin punto o guion). No usa listas de nombres.
    """
    nombre = _normalizar(tema)
    if not nombre:
        return False
    titulo = _normalizar(str(metadatos.get("titulo", "")))
    fichero = _normalizar(Path(str(metadatos.get("fuente", ""))).stem)
    compacto = nombre.replace(" ", "")
    for texto in (titulo, fichero):
        if f" {nombre} " in f" {texto} " or compacto in texto.split():
            return True
    return False


def _fuentes_por_nombre(coleccion: Chroma, temas: list[str]) -> dict[str, list[str]]:
    """Ficheros del corpus cuyo título o nombre coincide con cada tema.

    Solo lee los metadatos y reduce a pares únicos (fuente, título); no carga los textos. Los
    temas sin coincidencia no aparecen en el resultado.
    """
    if not temas:
        return {}
    datos = coleccion.get(include=["metadatas"])
    pares: set[tuple[str, str]] = set()
    for metadatos in datos["metadatas"] or []:
        if metadatos:
            pares.add(
                (str(metadatos.get("fuente", "")), str(metadatos.get("titulo", "")))
            )
    encontrados: dict[str, list[str]] = {}
    for tema in temas:
        fuentes = [
            fuente
            for fuente, titulo in sorted(pares)
            if coincide_nombre(tema, {"fuente": fuente, "titulo": titulo})
        ]
        if fuentes:
            encontrados[tema] = fuentes
    return encontrados


def tema_cubierto(tema: str, documentos: list[Document]) -> bool:
    """Indica si el corpus cubre el tema.

    Lo cubre si su nombre aparece como palabras completas en el título o en la fuente de algún
    fragmento, o si la mejor puntuación de relevancia alcanza RAG_UMBRAL_COBERTURA.
    """
    if not documentos:
        return False
    nombre = _normalizar(tema)
    if nombre and any(
        coincide_nombre(tema, documento.metadata) for documento in documentos
    ):
        return True
    puntuaciones = [
        float(documento.metadata["puntuacion"])
        for documento in documentos
        if documento.metadata.get("puntuacion") is not None
    ]
    return bool(puntuaciones) and max(puntuaciones) >= RAG_UMBRAL_COBERTURA


def _buscar(
    coleccion: Chroma,
    consulta: str,
    k: int,
    filtro: dict[str, str] | None = None,
    *,
    base_url: str | None = None,
) -> list[Document]:
    """Busca los k fragmentos más cercanos, añadiendo `puntuacion` cuando el espacio es coseno.

    Con `filtro` (por ejemplo, {"fuente": ruta}) la búsqueda se limita a los fragmentos que lo
    cumplen.
    """
    kwargs: dict[str, Any] = {"filter": filtro} if filtro else {}
    try:
        try:
            pares: list[tuple[Document, float | None]] = list(
                coleccion.similarity_search_with_relevance_scores(
                    consulta, k=k, **kwargs
                )
            )
        except ValueError:
            logger.warning(
                "La colección no admite puntuación de relevancia; se usa similarity_search",
                exc_info=True,
            )
            pares = [
                (documento, None)
                for documento in coleccion.similarity_search(consulta, k=k, **kwargs)
            ]
    except openai.APIError as error:
        logger.error(
            "Fallo al consultar el servidor de embeddings (url=%s)",
            base_url or EMBEDDINGS_BASE_URL,
            exc_info=True,
        )
        raise traducir_error_openai(error, base_url=base_url) from error

    documentos: list[Document] = []
    for documento, puntuacion in pares:
        if puntuacion is not None:
            documento.metadata["puntuacion"] = round(float(puntuacion), 4)
        documentos.append(documento)
    return documentos


def traducir_error_openai(
    error: Exception, *, base_url: str | None = None
) -> ErrorBaseDocumental:
    """Convierte un error del cliente de embeddings en un ErrorBaseDocumental legible."""
    url = base_url or EMBEDDINGS_BASE_URL
    if isinstance(error, ErrorBaseDocumental):
        return error
    if isinstance(error, openai.APITimeoutError):
        return ErrorBaseDocumental(
            f"El servidor de embeddings no respondió a tiempo en {url}."
        )
    if isinstance(error, openai.APIConnectionError):
        if es_error_certificado(error):
            return ErrorBaseDocumental(MENSAJE_CERTIFICADO)
        return ErrorBaseDocumental(
            f"El servidor de embeddings no es accesible en {url}. Revisa la URL y que "
            "el servicio de embeddings esté disponible."
        )
    if isinstance(error, openai.APIStatusError):
        return ErrorBaseDocumental(
            f"El servidor de embeddings en {url} respondió con un error HTTP "
            f"{error.status_code}."
        )
    return ErrorBaseDocumental(f"Error al consultar el servidor de embeddings: {error}")


def recuperar_documentos(consulta: str, api_key: str, k: int) -> list[Document]:
    """Recupera los k fragmentos más relevantes para una consulta."""
    return _buscar(abrir_coleccion(api_key), consulta, k)


def _etiqueta_tema(tema: str) -> str:
    """Nombre con el que se muestra un tema en el contexto."""
    return tema or "requisitos transversales"


def _texto_del_fragmento(documento: Document) -> str:
    """Texto del fragmento sin el prefijo «título > sección» que se añade para el embedding."""
    prefijo = f"{documento.metadata.get('titulo', '')} > {documento.metadata.get('seccion', '')}\n"
    texto = documento.page_content
    return texto[len(prefijo) :] if texto.startswith(prefijo) else texto


def formatear_contexto(
    documentos: list[Document],
    fuentes_por_tema: dict[str, list[str]],
    temas_sin_cobertura: list[str] | None = None,
) -> str:
    """Abre con las fuentes consultadas por tema y después muestra los fragmentos por fichero.

    Cada fichero forma un bloque que empieza por «[Fuente: ruta]»; dentro, cada fragmento va con
    su «Sección:» y su texto, ordenados por su índice. Los bloques van separados por «---».
    """
    sin_cobertura = set(temas_sin_cobertura or [])
    lineas = []
    for tema, fuentes in fuentes_por_tema.items():
        if tema in sin_cobertura or not fuentes:
            relacionados = (
                f" (documentos relacionados: {', '.join(fuentes)})" if fuentes else ""
            )
            lineas.append(
                f"- {_etiqueta_tema(tema)}: SIN INFORMACIÓN ESPECÍFICA EN EL CORPUS{relacionados}"
            )
        else:
            lineas.append(f"- {_etiqueta_tema(tema)}: {', '.join(fuentes)}")
    cabecera = "Tecnologías y fuentes consultadas:\n" + "\n".join(lineas)

    por_fichero: dict[str, list[Document]] = {}
    for documento in documentos:
        fuente = str(documento.metadata.get("fuente", "desconocida"))
        por_fichero.setdefault(fuente, []).append(documento)
    bloques = []
    for fuente, fragmentos in por_fichero.items():
        ordenados = sorted(
            fragmentos, key=lambda doc: int(doc.metadata.get("fragmento", 0))
        )
        cuerpo = "\n\n".join(
            f"Sección: {fragmento.metadata.get('seccion', '')}\n{_texto_del_fragmento(fragmento)}"
            for fragmento in ordenados
        )
        bloques.append(f"[Fuente: {fuente}]\n{cuerpo}")
    if not bloques:
        return cabecera
    return cabecera + "\n\n---\n\n" + "\n\n---\n\n".join(bloques)


def buscar_fragmentos(
    consulta: str,
    k: int | None = None,
    cache: dict[str, list[Document]] | None = None,
    api_key: str | None = None,
    *,
    base_url: str | None = None,
    embedding_model: str | None = None,
    query_instruction: str | None = None,
    collection_name: str | None = None,
) -> list[Document]:
    """Busca los k fragmentos más relevantes de una consulta, con la caché compartida.

    Usa la misma clave de caché que recuperar_contexto, así que una búsqueda ya hecha no abre el
    cliente de embeddings. Lanza ErrorBaseDocumental si no hay base o el servidor no responde.
    """
    limite = SEARCH_K if k is None else k
    nombre = collection_name or COLLECTION_NAME
    coleccion = abrir_coleccion(
        api_key,
        con_embeddings=False,
        base_url=base_url,
        embedding_model=embedding_model,
        query_instruction=query_instruction,
        collection_name=nombre,
    )
    buscador = _Buscador(
        api_key,
        limite,
        cache,
        id_coleccion(coleccion),
        base_url,
        embedding_model,
        query_instruction,
        nombre,
    )
    return buscador.buscar(consulta)


def formatear_fragmentos_herramienta(documentos: list[Document]) -> str:
    """Texto de los fragmentos que recibe el modelo como resultado de la herramienta.

    Cada fragmento va con su fichero y su sección en una cabecera «[Fuente: ... | Sección: ...]»,
    sin el prefijo «título > sección» y separado de los demás por «---».
    """
    if not documentos:
        return "No hay información sobre esto en el corpus."
    bloques = [
        f"[Fuente: {documento.metadata.get('fuente', 'desconocida')} | "
        f"Sección: {documento.metadata.get('seccion', '')}]\n{_texto_del_fragmento(documento)}"
        for documento in documentos
    ]
    return "\n\n---\n\n".join(bloques)


def referencias(documentos: list[Document]) -> list[tuple[str, list[str]]]:
    """Ficheros distintos en orden de aparición, cada uno con sus secciones distintas."""
    secciones_por_fichero: dict[str, list[str]] = {}
    for documento in documentos:
        fichero = str(documento.metadata.get("fuente", "desconocida"))
        secciones = secciones_por_fichero.setdefault(fichero, [])
        seccion = str(documento.metadata.get("seccion", "")).strip()
        if seccion and seccion not in secciones:
            secciones.append(seccion)
    return list(secciones_por_fichero.items())


def _identificador(documento: Document) -> str:
    """Identificador estable del fragmento (fichero y número de fragmento)."""
    return str(documento.metadata.get("id_fragmento", ""))


def _sin_repetidos(documentos: list[Document]) -> list[Document]:
    """Quita los fragmentos repetidos por id_fragmento, conservando el orden."""
    vistos: set[str] = set()
    unicos: list[Document] = []
    for documento in documentos:
        identificador = _identificador(documento)
        if identificador not in vistos:
            vistos.add(identificador)
            unicos.append(documento)
    return unicos


def _ordenar_unicos(documentos: list[Document]) -> list[Document]:
    """Ordena por puntuación de mayor a menor y deja una sola entrada por fragmento."""
    ordenados = sorted(
        documentos,
        key=lambda documento: float(documento.metadata.get("puntuacion") or 0.0),
        reverse=True,
    )
    return _sin_repetidos(ordenados)


def _ficheros_distintos(documentos: list[Document]) -> list[str]:
    """Ficheros distintos de los fragmentos, en el orden en que aparecen."""
    ficheros = [str(documento.metadata.get("fuente", "")) for documento in documentos]
    return list(dict.fromkeys(ficheros))


def recuperar_contexto(
    consultas: list[ConsultaRAG],
    api_key: str | None = None,
    k: int | None = None,
    cache: dict[str, list[Document]] | None = None,
    max_caracteres: int | None = None,
    *,
    base_url: str | None = None,
    embedding_model: str | None = None,
    query_instruction: str | None = None,
    collection_name: str | None = None,
) -> ResultadoRecuperacion:
    """Ejecuta las consultas, elige fragmentos por turnos entre temas y calcula la cobertura.

    Cada consulta devuelve sus k fragmentos más relevantes. Si el nombre de una tecnología
    coincide con el título o el fichero de un documento, su primera consulta se repite dentro de
    ese fichero y esos fragmentos van primero en su tema. Si se pasa `cache`, cada búsqueda ya
    hecha se reutiliza sin llamar al servidor de embeddings. Luego se eligen fragmentos por
    turnos entre temas, hasta RAG_MAX_FRAGMENTOS y, si se indica, sin superar max_caracteres
    (presupuesto calculado a partir de la ventana de contexto del modelo).
    """
    limite = SEARCH_K if k is None else k
    nombre = collection_name or COLLECTION_NAME
    coleccion = abrir_coleccion(
        api_key,
        con_embeddings=False,
        base_url=base_url,
        embedding_model=embedding_model,
        query_instruction=query_instruction,
        collection_name=nombre,
    )
    buscador = _Buscador(
        api_key,
        limite,
        cache,
        id_coleccion(coleccion),
        base_url,
        embedding_model,
        query_instruction,
        nombre,
    )

    documentos_por_tema: dict[str, list[Document]] = {}
    primeras: dict[str, str] = {}
    for consulta in consultas:
        logger.info(
            "Consulta RAG (tema=%s): %s", _etiqueta_tema(consulta.tema), consulta.texto
        )
        documentos = buscador.buscar(consulta.texto)
        documentos_por_tema.setdefault(consulta.tema, []).extend(documentos)
        if consulta.tema not in (TEMA_INTEGRACION, TEMA_TRANSVERSAL):
            primeras.setdefault(consulta.tema, consulta.texto)

    # Ficheros propios: la primera consulta de la tecnología se busca solo dentro de su fichero.
    propios: dict[str, list[Document]] = {}
    for tema, fuentes in _fuentes_por_nombre(coleccion, list(primeras)).items():
        for fuente in fuentes:
            logger.info("Consulta RAG restringida a %s (tema=%s)", fuente, tema)
            propios.setdefault(tema, []).extend(buscador.buscar(primeras[tema], fuente))
    total = sum(len(documentos) for documentos in documentos_por_tema.values())

    mejores = {
        tema: _sin_repetidos(propios.get(tema, []) + _ordenar_unicos(documentos))
        for tema, documentos in documentos_por_tema.items()
    }
    fuentes_por_tema = {
        tema: _ficheros_distintos(docs) for tema, docs in mejores.items()
    }
    orden = list(mejores)
    temas_sin_cobertura = [
        tema
        for tema in orden
        if tema not in (TEMA_INTEGRACION, TEMA_TRANSVERSAL)
        and not tema_cubierto(tema, mejores[tema])
    ]

    pendientes = {tema: list(mejores[tema]) for tema in orden}
    seleccion: list[Document] = []
    elegidos: set[str] = set()
    # La cabecera con las fuentes por tema también ocupa sitio en la ventana del modelo.
    usados = len(formatear_contexto([], fuentes_por_tema, temas_sin_cobertura))
    while len(seleccion) < RAG_MAX_FRAGMENTOS:
        avance = False
        for tema in orden:
            cola = pendientes[tema]
            while cola and _identificador(cola[0]) in elegidos:
                cola.pop(0)
            if not cola or len(seleccion) >= RAG_MAX_FRAGMENTOS:
                continue
            documento = cola.pop(0)
            fuente = str(documento.metadata.get("fuente", ""))
            tamano = len(documento.page_content) + len(fuente) + 20
            if max_caracteres is not None and usados + tamano > max_caracteres:
                # No cabe en la ventana del modelo: se descarta y se prueba el siguiente.
                avance = True
                continue
            elegidos.add(_identificador(documento))
            seleccion.append(documento)
            usados += tamano
            avance = True
        if not avance:
            break

    fuentes = _ficheros_distintos(seleccion)
    logger.info(
        "RAG: %d consultas, %d fragmentos recuperados, %d en el contexto de %d ficheros: %s",
        len(consultas),
        total,
        len(seleccion),
        len(fuentes),
        ", ".join(fuentes) or "ninguno",
    )
    logger.info(
        "RAG: consultas nuevas: %d, reutilizadas de la caché: %d",
        buscador.nuevas,
        buscador.reutilizadas,
    )
    logger.info(
        "RAG: temas sin cobertura: %s", ", ".join(temas_sin_cobertura) or "ninguno"
    )
    return ResultadoRecuperacion(
        contexto=formatear_contexto(seleccion, fuentes_por_tema, temas_sin_cobertura),
        fuentes=fuentes,
        fragmentos=len(seleccion),
        consultas=[consulta.texto for consulta in consultas],
        temas_sin_cobertura=temas_sin_cobertura,
        fuentes_por_tema=fuentes_por_tema,
        consultas_nuevas=buscador.nuevas,
        consultas_reutilizadas=buscador.reutilizadas,
    )
