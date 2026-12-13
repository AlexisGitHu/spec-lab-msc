"""Máquina de estados de las fases de SpecLab: transiciones permitidas y estado de los botones.

Lógica pura, sin Streamlit: el LLM solo detecta la fase que pide el usuario y este módulo
decide si el cambio es válido y qué botones se muestran en cada fase.
"""

FASE_PRODUCTO = "producto"
FASE_TECNICA = "tecnica"
FASE_FINALIZADO = "finalizado"
NOMBRES_FASE = {
    FASE_PRODUCTO: "Definición del producto (PRD)",
    FASE_TECNICA: "Documento técnico",
    FASE_FINALIZADO: "Finalizado",
}
# Únicas transiciones permitidas; el resto se rechaza con un mensaje fijo.
TRANSICIONES: dict[tuple[str, str], str] = {
    (
        FASE_PRODUCTO,
        FASE_TECNICA,
    ): "Del PRD al documento técnico; genera el PRD si hay cambios",
    (FASE_TECNICA, FASE_PRODUCTO): "Del documento técnico al PRD; no genera nada",
    (FASE_TECNICA, FASE_FINALIZADO): "Da por terminado el documento técnico; lo genera",
    (FASE_FINALIZADO, FASE_TECNICA): "Vuelve al documento técnico; no genera nada",
    (
        FASE_FINALIZADO,
        FASE_PRODUCTO,
    ): "Vuelve al PRD; el documento técnico queda obsoleto",
    (FASE_PRODUCTO, FASE_FINALIZADO): (
        "Da todo por terminado desde el PRD; regenera el PRD si hay cambios y habilita la "
        "última versión guardada del documento técnico"
    ),
}
MENSAJES_APERTURA: dict[str, str] = {
    FASE_PRODUCTO: "Volvemos al PRD. ¿Qué quieres cambiar?",
    FASE_TECNICA: (
        "Pasamos al documento técnico. ¿Qué stack tecnológico o restricciones técnicas tienes?"
    ),
    FASE_FINALIZADO: (
        "Documentos listos. Puedes descargarlos con los botones Generar. Si quieres cambiar "
        "algo, pídelo en el chat."
    ),
}
MENSAJE_TRANSICION_FINALIZADO = (
    "Aún no hay ningún documento técnico generado. Antes de finalizar hay que pasar por la "
    "fase técnica y definirlo."
)


def transicion_valida(origen: str, destino: str, hay_documento: bool = True) -> bool:
    """Indica si la máquina de estados permite pasar de una fase a otra.

    Saltar del PRD a finalizado solo es posible si ya existe un documento técnico guardado
    (de una vuelta anterior), porque finalizado ofrece su descarga.
    """
    if (origen, destino) == (FASE_PRODUCTO, FASE_FINALIZADO) and not hay_documento:
        return False
    return (origen, destino) in TRANSICIONES


def destinos_desde(origen: str) -> list[str]:
    """Fases a las que se puede pasar desde la fase indicada."""
    return [destino for (desde, destino) in TRANSICIONES if desde == origen]


def mensaje_transicion_invalida(origen: str, destino: str) -> str:
    """Explica el paso que falta cuando la transición pedida no está permitida."""
    if origen == destino:
        return f"Ya estás en la fase {NOMBRES_FASE[origen]}."
    if (origen, destino) == (FASE_PRODUCTO, FASE_FINALIZADO):
        # Solo se rechaza cuando aún no hay documento técnico guardado.
        return MENSAJE_TRANSICION_FINALIZADO
    return f"No se puede pasar de {NOMBRES_FASE[origen]} a {NOMBRES_FASE[destino]}."


def estado_botones(
    fase: str, hay_prd: bool, hay_documento: bool, documento_obsoleto: bool
) -> dict[str, str]:
    """Estado de los botones de documentos para una fase; no depende de Streamlit.

    Para «prd» y «documento» devuelve «deshabilitado», «generar» (descarga directa) o
    «actualizar» (regenerar y descargar). Para «csv» solo «deshabilitado» o «generar».
    """
    if fase == FASE_PRODUCTO:
        prd = "actualizar" if hay_prd else "deshabilitado"
        documento = "deshabilitado"
    elif fase == FASE_TECNICA:
        prd = "generar" if hay_prd else "deshabilitado"
        documento = (
            "actualizar"
            if hay_documento and not documento_obsoleto
            else "deshabilitado"
        )
    elif fase == FASE_FINALIZADO:
        prd = "generar" if hay_prd else "deshabilitado"
        documento = "generar" if hay_documento else "deshabilitado"
    else:
        raise ValueError(f"Fase desconocida: {fase}")
    csv = "generar" if fase == FASE_FINALIZADO and hay_prd else "deshabilitado"
    return {"prd": prd, "documento": documento, "csv": csv}


def pasos_fases(fase: str) -> list[tuple[str, str]]:
    """Devuelve cada fase con su estado respecto a la actual: «hecha», «actual» o «pendiente».

    Es solo indicativo de dónde se está; no describe transiciones ni acciones.
    """
    if fase not in NOMBRES_FASE:
        raise ValueError(f"Fase desconocida: {fase}")
    orden = list(NOMBRES_FASE)
    posicion = orden.index(fase)
    pasos: list[tuple[str, str]] = []
    for indice, nodo in enumerate(orden):
        if indice < posicion:
            estado = "hecha"
        elif indice == posicion:
            estado = "actual"
        else:
            estado = "pendiente"
        pasos.append((NOMBRES_FASE[nodo], estado))
    return pasos
