"""Exportaciones deterministas desde datos validados: no requieren un LLM."""

import csv
import io

from esquemas import PRD, DocumentoTecnico

ETIQUETA_PROYECTO = "speclab"
CABECERA_CSV = ["Summary", "Issue Type", "Description", "Labels"]
TIPO_HISTORIA_CSV = "Story"
SIN_FUENTES = "Ninguna fuente del corpus aplicable."
SIN_DECISIONES = "Ninguna."


def _linea(texto: str) -> str:
    """Reduce un texto a una sola línea con espacios simples."""
    return " ".join(texto.split())


def _celda(texto: str) -> str:
    """Prepara un texto para una celda Markdown: una sola línea y barras verticales escapadas."""
    return _linea(texto).replace("|", "\\|")


def _lista(elementos: list[str]) -> str:
    """Convierte los elementos en una lista Markdown con guiones."""
    return "\n".join(f"- {_linea(elemento)}" for elemento in elementos)


def _unir(bloques: list[str]) -> str:
    """Une bloques de Markdown con una línea en blanco entre ellos y termina en salto de línea."""
    return "\n\n".join(bloques) + "\n"


def _tabla_casos(prd: PRD) -> str:
    """Tabla Markdown de los casos de uso del PRD."""
    filas = ["| Identificador | Nombre | Actor | Descripción |", "|---|---|---|---|"]
    for caso in prd.casos_uso:
        filas.append(
            f"| {_celda(caso.identificador)} | {_celda(caso.nombre)} | "
            f"{_celda(caso.actor)} | {_celda(caso.descripcion)} |"
        )
    return "\n".join(filas)


def _bloques_historia(historia: PRD.HistoriaUsuario) -> list[str]:
    """Bloques Markdown de una historia de usuario del PRD."""
    return [
        f"### {_linea(historia.identificador)}. {_linea(historia.titulo)}",
        f"**Caso de uso asociado:** {_linea(historia.caso_uso_asociado)}.",
        historia.enunciado,
        "**Criterios de aceptación**",
        _lista(historia.criterios_aceptacion),
    ]


def _contar(cantidad: int, singular: str) -> str:
    """Cantidad con el sustantivo en singular o plural."""
    return f"{cantidad} {singular}" if cantidad == 1 else f"{cantidad} {singular}s"


def _resumen_estados(documento: DocumentoTecnico) -> str:
    """Línea con el recuento de tecnologías confirmadas, propuestas y pendientes."""
    confirmadas = len(documento.tecnologias_por_estado("confirmada"))
    propuestas = len(documento.tecnologias_por_estado("propuesta"))
    pendientes = len(documento.tecnologias_por_estado("pendiente"))
    return (
        f"**Resumen de estados:** {_contar(confirmadas, 'confirmada')}, "
        f"{_contar(propuestas, 'propuesta')}, {_contar(pendientes, 'pendiente')}."
    )


def _bloques_tecnologia(tecnologia: DocumentoTecnico.TecnologiaSeleccionada) -> list[str]:
    """Bloques Markdown de una tecnología seleccionada."""
    return [
        f"### {_linea(tecnologia.nombre)}",
        f"**Estado:** {_linea(tecnologia.estado)}.",
        f"**Categoría:** {_linea(tecnologia.categoria)}",
        f"**Función:** {_linea(tecnologia.funcion)}",
        f"**Justificación:** {_linea(tecnologia.justificacion)}",
    ]


def prd_a_markdown(prd: PRD) -> str:
    """Convierte el PRD validado en Markdown con las secciones numeradas del documento."""
    bloques = [
        "# PRD",
        "## 1. Introducción",
        prd.introduccion,
        "## 2. Objetivos de la aplicación",
        _lista(prd.objetivos),
        "## 3. Casos de uso",
        _tabla_casos(prd),
        "## 4. Historias de usuario",
    ]
    for historia in prd.historias_usuario:
        bloques.extend(_bloques_historia(historia))
    if prd.aspectos_pendientes:
        bloques.extend(["## 5. Aspectos pendientes", _lista(prd.aspectos_pendientes)])
    return _unir(bloques)


def documento_tecnico_a_markdown(documento: DocumentoTecnico) -> str:
    """Convierte el documento técnico validado en Markdown con sus cinco secciones."""
    bloques = [
        "# Documento técnico",
        "## 1. Contexto y restricciones",
        documento.contexto_restricciones,
        _resumen_estados(documento),
        "## 2. Tecnologías seleccionadas",
    ]
    for tecnologia in documento.tecnologias:
        bloques.extend(_bloques_tecnologia(tecnologia))

    bloques.extend(
        [
            "## 3. Organización e integración de componentes",
            documento.organizacion_integracion,
            "## 4. Reglas de desarrollo",
            _lista(documento.reglas_desarrollo),
            "## 5. Fuentes y decisiones pendientes",
        ]
    )
    if documento.fuentes:
        bloques.append(
            "\n".join(
                f"- **{_linea(fuente.fuente)}:** {_linea(fuente.uso)}"
                for fuente in documento.fuentes
            )
        )
    else:
        bloques.append(f"- {SIN_FUENTES}")

    bloques.append("**Decisiones pendientes**")
    if documento.decisiones_pendientes:
        bloques.append(_lista(documento.decisiones_pendientes))
    else:
        bloques.append(f"- {SIN_DECISIONES}")
    if documento.informacion_insuficiente:
        bloques.extend(
            [
                "**Información no cubierta por el corpus**",
                _lista(documento.informacion_insuficiente),
            ]
        )
    return _unir(bloques)


def historias_a_csv(prd: PRD) -> str:
    """Historias de usuario del PRD como CSV para importar en Jira (sin BOM)."""
    casos = {caso.identificador: caso for caso in prd.casos_uso}
    salida = io.StringIO()
    escritor = csv.writer(salida, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    escritor.writerow(CABECERA_CSV)
    for historia in prd.historias_usuario:
        caso = casos.get(historia.caso_uso_asociado)
        referencia = f"Caso de uso: {historia.caso_uso_asociado}"
        if caso is not None:
            referencia += f" - {_linea(caso.nombre)}"
        descripcion = (
            f"{historia.enunciado}\n\n{referencia}\n\nCriterios de aceptación:\n"
            + "\n".join(f"- {criterio}" for criterio in historia.criterios_aceptacion)
        )
        escritor.writerow(
            [
                f"{historia.identificador}. {_linea(historia.titulo)}",
                TIPO_HISTORIA_CSV,
                descripcion,
                ETIQUETA_PROYECTO,
            ]
        )
    return salida.getvalue()
