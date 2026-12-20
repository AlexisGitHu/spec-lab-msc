"""Carga cada Markdown con Unstructured por elementos, lo divide en fragmentos e indexa ChromaDB.

Cada elemento Title abre una sección; el texto de cada sección se divide con un divisor recursivo.
Cada fragmento conserva su procedencia (fichero, área, título, sección e índice) y se guarda con
un id estable (`fuente#índice`) para poder identificar la fuente que se usó.
"""

import logging
import os
import sys
import time
import warnings
from collections import Counter
from math import ceil
from pathlib import Path

import openai
from chromadb.errors import NotFoundError
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from entorno import configurar_registro, ruta_proyecto
from rag import (
    BATCH_SIZE,
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    EMBEDDINGS_BASE_URL,
    EMBEDDINGS_MODEL,
    EMBEDDINGS_QUERY_INSTRUCTION,
    EmbeddingsQwen,
    ErrorBaseDocumental,
    crear_cliente_chroma,
    crear_embeddings,
    traducir_error_openai,
)

# Evita la telemetría de Unstructured (packages.unstructured.io). Se fija antes de cargarlo, que
# se hace de forma diferida dentro de _cargar_fragmentos.
os.environ.setdefault("SCARF_NO_ANALYTICS", "true")
os.environ.setdefault("DO_NOT_TRACK", "true")
os.environ.setdefault("UNSTRUCTURED_DISABLE_NOTICE", "1")

logger = logging.getLogger(__name__)

CORPUS_PATH = ruta_proyecto(os.getenv("CORPUS_PATH", "corpus"))
FRAGMENTO_TAMANO = int(os.getenv("FRAGMENTO_TAMANO", "1000"))
FRAGMENTO_SOLAPAMIENTO = int(os.getenv("FRAGMENTO_SOLAPAMIENTO", "150"))
SEPARADORES = ["\n\n", "\n", ". ", " ", ""]


def _crear_divisor() -> RecursiveCharacterTextSplitter:
    """Divisor recursivo de texto con el tamaño y el solapamiento configurados."""
    return RecursiveCharacterTextSplitter(
        chunk_size=FRAGMENTO_TAMANO,
        chunk_overlap=FRAGMENTO_SOLAPAMIENTO,
        separators=SEPARADORES,
    )


def _agrupar_secciones(
    elementos: list[Document], respaldo: str
) -> tuple[str, list[tuple[str, str]]]:
    """Agrupa los elementos por secciones y devuelve el título del documento y (sección, texto).

    Cada elemento Title abre una sección nueva con su texto como nombre; el primero es el título
    del documento. El resto de elementos se añaden a la sección actual. Las secciones sin texto
    se descartan. Si no hay ningún Title, el título es `respaldo`.
    """
    titulos = [
        str(elemento.page_content).strip()
        for elemento in elementos
        if elemento.metadata.get("category") == "Title"
        and str(elemento.page_content).strip()
    ]
    titulo = titulos[0] if titulos else respaldo
    secciones: list[tuple[str, list[str]]] = [(titulo, [])]
    for elemento in elementos:
        texto = str(elemento.page_content).strip()
        if not texto:
            continue
        if elemento.metadata.get("category") == "Title":
            secciones.append((texto, []))
        else:
            secciones[-1][1].append(texto)
    return titulo, [
        (nombre, "\n".join(partes)) for nombre, partes in secciones if partes
    ]


def _fragmentos_del_fichero(
    ruta: Path, elementos: list[Document], divisor: RecursiveCharacterTextSplitter
) -> list[Document]:
    """Convierte los elementos de un Markdown en fragmentos con su procedencia."""
    fuente = ruta.relative_to(CORPUS_PATH).as_posix()
    titulo, secciones = _agrupar_secciones(elementos, ruta.stem)
    fragmentos: list[Document] = []
    for seccion, texto in secciones:
        for trozo in divisor.split_text(texto):
            indice = len(fragmentos)
            fragmentos.append(
                Document(
                    page_content=f"{titulo} > {seccion}\n{trozo}",
                    metadata={
                        "fuente": fuente,
                        "area": ruta.parent.name,
                        "titulo": titulo,
                        "seccion": seccion,
                        "fragmento": indice,
                        "id_fragmento": f"{fuente}#{indice:03d}",
                    },
                )
            )
    return fragmentos


def _cargar_fragmentos(archivos: list[Path]) -> list[Document]:
    """Carga cada Markdown con Unstructured por elementos y devuelve todos sus fragmentos."""
    # langchain-community avisa de su retirada; el cargador sigue siendo el previsto en PLAN.md.
    warnings.filterwarnings("ignore", message="`langchain-community` is being sunset")
    from langchain_community.document_loaders import UnstructuredMarkdownLoader

    divisor = _crear_divisor()
    fragmentos: list[Document] = []
    fallidos: list[str] = []
    for ruta in archivos:
        fuente = ruta.relative_to(CORPUS_PATH).as_posix()
        try:
            elementos = UnstructuredMarkdownLoader(str(ruta), mode="elements").load()
            generados = _fragmentos_del_fichero(ruta, elementos, divisor)
        except Exception:
            logger.error("No se ha podido cargar el fichero %s", fuente, exc_info=True)
            fallidos.append(fuente)
            continue
        if not generados:
            logger.error("El fichero %s no tiene contenido tras la carga", fuente)
            fallidos.append(fuente)
            continue
        fragmentos.extend(generados)
    if fallidos:
        raise RuntimeError(
            "No se han podido cargar estos ficheros: "
            + ", ".join(fallidos)
            + ". No se ha modificado la base."
        )
    return fragmentos


def _preparar_embeddings(
    api_key: str,
    base_url: str,
    embedding_model: str,
    query_instruction: str | None,
) -> EmbeddingsQwen:
    """Crea los embeddings y comprueba la conexión antes de tocar la base."""
    try:
        embeddings = crear_embeddings(
            api_key,
            base_url=base_url,
            embedding_model=embedding_model,
            query_instruction=query_instruction,
        )
        embeddings.embed_query("prueba de conexión")
    except (ErrorBaseDocumental, openai.APIError) as error:
        logger.error(
            "Sin conexión utilizable con el servidor de embeddings", exc_info=True
        )
        mensaje = traducir_error_openai(error, base_url=base_url)
        raise RuntimeError(f"{mensaje} No se ha modificado la base.") from error
    return embeddings


def _contar(numero: int, singular: str, plural: str) -> str:
    """Número seguido de la palabra en singular o en plural."""
    return f"{numero} {singular if numero == 1 else plural}"


def indexar(
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    embedding_model: str | None = None,
    query_instruction: str | None = None,
    collection_name: str | None = None,
) -> None:
    """Carga los Markdown, los divide en fragmentos, los indexa y muestra lo almacenado."""
    configurar_registro()
    inicio = time.perf_counter()

    # 1. Obtenemos la clave del servidor de embeddings (TEI normalmente no la exige).
    clave_embeddings = (
        os.getenv("EMBEDDINGS_API_KEY", "EMPTY") if api_key is None else api_key
    ).strip() or "EMPTY"
    url_embeddings = base_url or EMBEDDINGS_BASE_URL
    modelo_embeddings = embedding_model or EMBEDDINGS_MODEL
    nombre_coleccion = collection_name or COLLECTION_NAME
    instruccion_consulta = (
        EMBEDDINGS_QUERY_INSTRUCTION
        if query_instruction is None
        else query_instruction
    )

    # 2. Cargamos los Markdown y los dividimos en fragmentos.
    archivos = sorted(
        archivo
        for archivo in CORPUS_PATH.rglob("*")
        if archivo.is_file() and archivo.suffix.lower() == ".md"
    )
    if not archivos:
        raise RuntimeError(f"No hay documentos Markdown en {CORPUS_PATH}")
    fragmentos = _cargar_fragmentos(archivos)
    logger.info(
        "Corpus fragmentado: %d fragmentos de %d ficheros en %s",
        len(fragmentos),
        len(archivos),
        CORPUS_PATH,
    )

    # 3. Configuramos embeddings e indexamos en lotes.
    embeddings = _preparar_embeddings(
        clave_embeddings, url_embeddings, modelo_embeddings, instruccion_consulta
    )
    logger.info(
        "Conexión con el servidor de embeddings comprobada (url=%s)", url_embeddings
    )

    # Indexamos. Previamente borramos la colección en caso de que exista.
    cliente = crear_cliente_chroma()
    try:
        cliente.delete_collection(nombre_coleccion)
        logger.info("Colección %s borrada para reindexar", nombre_coleccion)
    except NotFoundError:
        logger.info("La colección %s no existía; se crea", nombre_coleccion)

    almacen = Chroma(
        client=cliente,
        collection_name=nombre_coleccion,
        embedding_function=embeddings,
        collection_metadata={"hnsw:space": "cosine"},
    )
    lotes = ceil(len(fragmentos) / BATCH_SIZE)
    for numero, posicion in enumerate(range(0, len(fragmentos), BATCH_SIZE), start=1):
        lote = fragmentos[posicion : posicion + BATCH_SIZE]
        try:
            almacen.add_documents(
                lote, ids=[fragmento.metadata["id_fragmento"] for fragmento in lote]
            )
        except (ErrorBaseDocumental, openai.APIError) as error:
            logger.error(
                "Fallo al indexar el lote %d de %d", numero, lotes, exc_info=True
            )
            mensaje = traducir_error_openai(error)
            raise RuntimeError(
                f"{mensaje} La base queda incompleta: vuelve a ejecutar el indexador."
            ) from error
        print(f"Lote {numero}/{lotes}: {len(lote)} fragmentos indexados")

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    coleccion = cliente.get_collection(nombre_coleccion)
    registros = coleccion.count()
    if registros != len(fragmentos):
        raise RuntimeError(
            f"La base tiene {registros} registros y se esperaban {len(fragmentos)}. "
            "Vuelve a ejecutar el indexador."
        )
    guardados = coleccion.get(include=["metadatas"])
    por_fuente: Counter[tuple[str, str]] = Counter()
    for metadatos in guardados["metadatas"] or []:
        por_fuente[(str(metadatos.get("area")), str(metadatos.get("fuente")))] += 1
    areas = sorted({area for area, _ in por_fuente})
    ficheros = len(por_fuente)

    print(
        f"Indexados {_contar(registros, 'fragmento', 'fragmentos')} de "
        f"{_contar(ficheros, 'fichero', 'ficheros')} en {CHROMA_DB_PATH} "
        f"(colección {nombre_coleccion})"
    )
    for area in areas:
        pares = sorted(
            (fuente, n) for (a, fuente), n in por_fuente.items() if a == area
        )
        print(f"{area} ({_contar(len(pares), 'fichero', 'ficheros')}):")
        for fuente, numero in pares:
            print(f"  - {fuente} ({_contar(numero, 'fragmento', 'fragmentos')})")
    duracion = time.perf_counter() - inicio
    logger.info(
        "Indexación completada: %d fragmentos de %d ficheros en %.2f s",
        registros,
        ficheros,
        duracion,
    )
    print(f"Duración total: {duracion:.1f} s")


if __name__ == "__main__":
    try:
        indexar()
    except RuntimeError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
