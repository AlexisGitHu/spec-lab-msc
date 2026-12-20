"""Estructuras de los documentos que genera SpecLab.

Incluye el PRD y el documento técnico del producto. También hay estructuras para la
especificación, el plan y las tareas de una historia, adaptadas de las plantillas de
GitHub Spec Kit.

Las clases internas describen sus elementos. Salvo que se indique lo contrario,
los campos son obligatorios. Pydantic comprueba los tipos, y los validadores de
coherencia de este módulo comprueban el contenido generado: formato de los
identificadores, fórmula de los enunciados, referencias entre casos de uso e
historias, duplicados, listas vacías y estados de las tecnologías.
"""

import re
from typing import Literal, Self, get_args

from pydantic import BaseModel, Field, ValidationInfo, field_validator, model_validator

PATRON_CASO_USO = r"^CU-\d{2}$"
PATRON_HISTORIA = r"^HU-\d{2}$"
ESTADOS_TECNOLOGIA = ("confirmada", "propuesta", "pendiente")
PATRON_ENUNCIADO = r"^como\b.*\bquiero\b.*\bpara\b"


def _texto_no_vacio(valor: str, campo: str) -> str:
    """Devuelve el texto sin espacios sobrantes y rechaza el texto vacío."""
    limpio = valor.strip()
    if not limpio:
        raise ValueError(f"El campo «{campo}» no puede estar vacío")
    return limpio


def _identificador(valor: str, patron: str, mensaje: str) -> str:
    """Normaliza un identificador a mayúsculas y comprueba su formato."""
    normalizado = valor.strip().upper()
    if not re.fullmatch(patron, normalizado):
        raise ValueError(mensaje)
    return normalizado


def _lista_no_vacia(
    valores: list[str], campo: str, permitir_vacia: bool = False
) -> list[str]:
    """Comprueba una lista de textos: sin entradas vacías y, salvo excepción, con elementos."""
    if not valores:
        if permitir_vacia:
            return []
        raise ValueError(f"El campo «{campo}» debe tener al menos un elemento")
    limpios = [valor.strip() for valor in valores]
    if not all(limpios):
        raise ValueError(f"El campo «{campo}» no puede contener entradas vacías")
    return limpios


def _con_elementos[T](valores: list[T], campo: str) -> list[T]:
    """Exige que una lista de elementos estructurados tenga al menos uno."""
    if not valores:
        raise ValueError(f"El campo «{campo}» debe tener al menos un elemento")
    return valores


def _validar_enunciado(valor: str) -> str:
    """Comprueba que el enunciado siga la fórmula «Como..., quiero..., para...»."""
    limpio = _texto_no_vacio(valor, "enunciado")
    if not re.search(PATRON_ENUNCIADO, limpio, re.IGNORECASE | re.DOTALL):
        raise ValueError(
            "El enunciado debe seguir la fórmula "
            "«Como [usuario], quiero [acción], para [beneficio]»"
        )
    return limpio


def _duplicados(valores: list[str]) -> list[str]:
    """Devuelve, sin repetir, los valores que aparecen más de una vez."""
    vistos: set[str] = set()
    repetidos: list[str] = []
    for valor in valores:
        if valor in vistos and valor not in repetidos:
            repetidos.append(valor)
        vistos.add(valor)
    return repetidos


class PRD(BaseModel):
    """Documento de requisitos del producto."""

    class CasoUso(BaseModel):
        """Caso de uso del sistema con su actor principal."""

        identificador: str = Field(
            description="Identificador del caso de uso con formato CU-01 (CU- y dos dígitos)"
        )
        nombre: str = Field(description="Nombre breve del caso de uso")
        actor: str = Field(
            description="Actor principal que inicia o participa en el caso de uso"
        )
        descripcion: str = Field(
            description="Descripción breve del objetivo del actor en este caso de uso"
        )

        @field_validator("identificador", mode="after")
        @classmethod
        def validar_identificador(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_CASO_USO,
                "El identificador de caso de uso debe tener el formato CU-01",
            )

        @field_validator("nombre", "actor", "descripcion", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

    class HistoriaUsuario(BaseModel):
        """Historia de usuario vinculada a un caso de uso."""

        identificador: str = Field(
            description="Identificador de la historia con formato HU-01 (HU- y dos dígitos)"
        )
        titulo: str = Field(description="Título breve de la historia")
        caso_uso_asociado: str = Field(
            description=(
                "Identificador CU-01 del caso de uso al que pertenece; debe existir en casos_uso"
            )
        )
        enunciado: str = Field(
            description="Frase con la fórmula «Como [usuario], quiero [acción], para [beneficio]»"
        )
        criterios_aceptacion: list[str] = Field(
            description=(
                "Entre 3 y 6 criterios verificables que dan la historia por terminada, "
                "incluido al menos un caso de error, límite o permiso cuando aplique"
            )
        )

        @field_validator("identificador", mode="after")
        @classmethod
        def validar_identificador(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_HISTORIA,
                "El identificador de historia de usuario debe tener el formato HU-01",
            )

        @field_validator("caso_uso_asociado", mode="after")
        @classmethod
        def validar_caso_asociado(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_CASO_USO,
                "El caso de uso asociado debe tener el formato CU-01",
            )

        @field_validator("titulo", mode="after")
        @classmethod
        def validar_titulo(cls, valor: str) -> str:
            return _texto_no_vacio(valor, "titulo")

        @field_validator("enunciado", mode="after")
        @classmethod
        def validar_enunciado(cls, valor: str) -> str:
            return _validar_enunciado(valor)

        @field_validator("criterios_aceptacion", mode="after")
        @classmethod
        def validar_criterios(cls, valores: list[str]) -> list[str]:
            # Las entradas vacías se descartan; después debe quedar al menos un criterio.
            con_texto = [valor for valor in valores if valor.strip()]
            return _lista_no_vacia(con_texto, "criterios_aceptacion")

    introduccion: str = Field(
        description="Párrafo que presenta el producto, su contexto y su propósito"
    )
    objetivos: list[str] = Field(
        description="Objetivos de negocio o de usuario que el producto debe cumplir; al menos uno"
    )
    casos_uso: list[CasoUso] = Field(
        description=(
            "Casos de uso: uno por cada objetivo distinto de un actor, sin agrupar actores, "
            "permisos u objetivos diferentes; identificadores únicos"
        )
    )
    historias_usuario: list[HistoriaUsuario] = Field(
        description=(
            "Historias de usuario pequeñas, una capacidad cada una y varias por caso de uso "
            "cuando haga falta; cada una apunta a un caso de uso existente"
        )
    )
    aspectos_pendientes: list[str] = Field(
        default_factory=list,
        description="Aspectos del producto que siguen sin definirse; no son decisiones confirmadas",
    )

    @field_validator("introduccion", mode="after")
    @classmethod
    def validar_introduccion(cls, valor: str) -> str:
        return _texto_no_vacio(valor, "introduccion")

    @field_validator("objetivos", mode="after")
    @classmethod
    def validar_objetivos(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "objetivos")

    @field_validator("casos_uso", "historias_usuario", mode="after")
    @classmethod
    def validar_no_vacias(cls, valores: list, info: ValidationInfo) -> list:
        return _con_elementos(valores, info.field_name or "")

    @field_validator("aspectos_pendientes", mode="after")
    @classmethod
    def validar_aspectos(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "aspectos_pendientes", permitir_vacia=True)

    @model_validator(mode="after")
    def validar_coherencia(self) -> Self:
        ids_casos = [caso.identificador for caso in self.casos_uso]
        repetidos = _duplicados(ids_casos)
        if repetidos:
            raise ValueError(
                "Identificadores de caso de uso duplicados: " + ", ".join(repetidos)
            )

        ids_historias = [historia.identificador for historia in self.historias_usuario]
        repetidos = _duplicados(ids_historias)
        if repetidos:
            raise ValueError(
                "Identificadores de historia de usuario duplicados: "
                + ", ".join(repetidos)
            )

        existentes = set(ids_casos)
        for historia in self.historias_usuario:
            if historia.caso_uso_asociado not in existentes:
                raise ValueError(
                    f"La historia {historia.identificador} apunta al caso de uso "
                    f"{historia.caso_uso_asociado}, que no existe en casos_uso"
                )
        return self

    def historias_de(self, identificador_caso: str) -> list[HistoriaUsuario]:
        """Devuelve las historias de usuario asociadas al caso de uso indicado."""
        buscado = identificador_caso.strip().upper()
        return [h for h in self.historias_usuario if h.caso_uso_asociado == buscado]


class DocumentoTecnico(BaseModel):
    """Tecnologías y criterios de desarrollo propuestos para el producto."""

    class TecnologiaSeleccionada(BaseModel):
        """Tecnología propuesta para el producto, con su estado de decisión."""

        nombre: str = Field(
            description="Nombre de la tecnología, por ejemplo Python o ChromaDB"
        )
        funcion: str = Field(description="Función que cumple dentro del producto")
        justificacion: str = Field(
            description="Motivo de la elección, basado en el corpus o en las restricciones"
        )
        estado: str = Field(
            description=(
                "Uno de: confirmada (decidida), propuesta (recomendada, pendiente de aprobación) "
                "o pendiente (sin decidir)"
            )
        )
        categoria: str = Field(
            default="general",
            description=(
                "Área: lenguaje, backend, frontend, base de datos, "
                "infraestructura, seguridad, pruebas, etc."
            ),
        )

        @field_validator(
            "nombre", "funcion", "justificacion", "categoria", mode="after"
        )
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

        @field_validator("estado", mode="after")
        @classmethod
        def validar_estado(cls, valor: str) -> str:
            normalizado = valor.strip().lower()
            if normalizado not in ESTADOS_TECNOLOGIA:
                raise ValueError(
                    f"El estado «{valor}» no es válido; los estados admitidos son: "
                    + ", ".join(ESTADOS_TECNOLOGIA)
                )
            return normalizado

    class FuenteTecnica(BaseModel):
        """Fuente del corpus que respalda una decisión técnica."""

        fuente: str = Field(description="Ruta o nombre del documento del corpus citado")
        uso: str = Field(description="Qué aporta esa fuente a la propuesta técnica")

        @field_validator("fuente", "uso", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

    contexto_restricciones: str = Field(
        description="Contexto del proyecto y restricciones técnicas o de negocio que lo condicionan"
    )
    tecnologias: list[TecnologiaSeleccionada] = Field(
        description="Tecnologías propuestas; al menos una, sin nombres repetidos"
    )
    organizacion_integracion: str = Field(
        description="Cómo se organizan los componentes y cómo se integran entre sí"
    )
    reglas_desarrollo: list[str] = Field(
        description="Reglas de desarrollo que debe seguir el equipo; al menos una"
    )
    fuentes: list[FuenteTecnica] = Field(
        description="Fuentes del corpus que sustentan las decisiones; puede estar vacía"
    )
    decisiones_pendientes: list[str] = Field(
        description="Decisiones técnicas que aún no se han tomado; puede estar vacía"
    )
    informacion_insuficiente: list[str] = Field(
        default_factory=list,
        description="Temas para los que el corpus no aporta información suficiente",
    )

    @field_validator("contexto_restricciones", "organizacion_integracion", mode="after")
    @classmethod
    def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
        return _texto_no_vacio(valor, info.field_name or "")

    @field_validator("tecnologias", mode="after")
    @classmethod
    def validar_tecnologias(cls, valores: list) -> list:
        return _con_elementos(valores, "tecnologias")

    @field_validator("reglas_desarrollo", mode="after")
    @classmethod
    def validar_reglas(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "reglas_desarrollo")

    @field_validator("decisiones_pendientes", "informacion_insuficiente", mode="after")
    @classmethod
    def validar_listas_opcionales(
        cls, valores: list[str], info: ValidationInfo
    ) -> list[str]:
        return _lista_no_vacia(valores, info.field_name or "", permitir_vacia=True)

    @model_validator(mode="after")
    def validar_coherencia(self) -> Self:
        nombres = [tecnologia.nombre.lower() for tecnologia in self.tecnologias]
        repetidos = _duplicados(nombres)
        if repetidos:
            raise ValueError(
                "Tecnologías duplicadas (sin distinguir mayúsculas): "
                + ", ".join(repetidos)
            )

        if not self.fuentes and not self.informacion_insuficiente:
            raise ValueError(
                "Si no se citan fuentes del corpus hay que indicar la información insuficiente"
            )
        return self

    def tecnologias_por_estado(self, estado: str) -> list[TecnologiaSeleccionada]:
        """Devuelve las tecnologías cuyo estado coincide con el indicado."""
        buscado = estado.strip().lower()
        return [t for t in self.tecnologias if t.estado == buscado]


PATRON_REQUISITO = r"^RF-\d{3}$"
PATRON_TAREA = r"^T\d{3}$"


class EspecificacionHistoria(BaseModel):
    """Especificación de una historia de usuario, adaptada de la plantilla de Spec Kit."""

    class Escenarios(BaseModel):
        """Recorridos de uso de la historia."""

        flujo_principal: str = Field(
            description="Pasos desde la acción inicial hasta el resultado observable"
        )
        flujos_alternativos: list[str] = Field(
            default_factory=list,
            description="Variaciones relevantes del flujo principal; puede estar vacía",
        )

        @field_validator("flujo_principal", mode="after")
        @classmethod
        def validar_flujo_principal(cls, valor: str) -> str:
            return _texto_no_vacio(valor, "flujo_principal")

        @field_validator("flujos_alternativos", mode="after")
        @classmethod
        def validar_flujos_alternativos(cls, valores: list[str]) -> list[str]:
            return _lista_no_vacia(valores, "flujos_alternativos", permitir_vacia=True)

    class RequisitoFuncional(BaseModel):
        """Requisito funcional numerado de la especificación."""

        identificador: str = Field(
            description="Identificador del requisito con formato RF-001 (RF- y tres dígitos)"
        )
        descripcion: str = Field(
            description="Comportamiento concreto y verificable que debe ofrecer el sistema"
        )

        @field_validator("identificador", mode="after")
        @classmethod
        def validar_identificador(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_REQUISITO,
                "El identificador de requisito debe tener el formato RF-001",
            )

        @field_validator("descripcion", mode="after")
        @classmethod
        def validar_descripcion(cls, valor: str) -> str:
            return _texto_no_vacio(valor, "descripcion")

    class CriterioAceptacion(BaseModel):
        """Criterio de aceptación en formato Given, When, Then."""

        dado: str = Field(
            description="Estado inicial o precondición del criterio (Given)"
        )
        cuando: str = Field(
            description="Acción que realiza el usuario o el sistema (When)"
        )
        entonces: str = Field(description="Resultado observable que se espera (Then)")

        @field_validator("dado", "cuando", "entonces", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

    historia_id: str = Field(
        description="Identificador de la historia con formato HU-01"
    )
    titulo: str = Field(description="Título breve de la historia")
    historia_alcance: str = Field(
        description=(
            "Enunciado de la historia del PRD, valor que aporta y qué queda fuera del alcance"
        )
    )
    escenarios: Escenarios = Field(
        description="Flujo principal y flujos alternativos de uso"
    )
    requisitos_funcionales: list[RequisitoFuncional] = Field(
        description="Requisitos RF numerados; al menos uno, sin identificadores repetidos"
    )
    criterios_aceptacion: list[CriterioAceptacion] = Field(
        description="Criterios Given, When, Then que dan la historia por terminada; al menos uno"
    )
    casos_limite: list[str] = Field(
        description="Casos límite o errores con su comportamiento esperado; al menos uno"
    )
    supuestos_pendientes: list[str] = Field(
        default_factory=list,
        description="Supuestos adoptados o decisiones por confirmar; vacía equivale a «Ninguno»",
    )

    @field_validator("historia_id", mode="after")
    @classmethod
    def validar_historia_id(cls, valor: str) -> str:
        return _identificador(
            valor,
            PATRON_HISTORIA,
            "El identificador de historia de usuario debe tener el formato HU-01",
        )

    @field_validator("titulo", "historia_alcance", mode="after")
    @classmethod
    def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
        return _texto_no_vacio(valor, info.field_name or "")

    @field_validator("requisitos_funcionales", "criterios_aceptacion", mode="after")
    @classmethod
    def validar_no_vacias(cls, valores: list, info: ValidationInfo) -> list:
        return _con_elementos(valores, info.field_name or "")

    @field_validator("casos_limite", mode="after")
    @classmethod
    def validar_casos_limite(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "casos_limite")

    @field_validator("supuestos_pendientes", mode="after")
    @classmethod
    def validar_supuestos(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "supuestos_pendientes", permitir_vacia=True)

    @model_validator(mode="after")
    def validar_coherencia(self) -> Self:
        repetidos = _duplicados(self.identificadores_requisitos())
        if repetidos:
            raise ValueError(
                "Identificadores de requisito duplicados: " + ", ".join(repetidos)
            )
        return self

    def identificadores_requisitos(self) -> list[str]:
        """Devuelve los identificadores de los requisitos en el orden del documento."""
        return [requisito.identificador for requisito in self.requisitos_funcionales]


class PlanHistoria(BaseModel):
    """Plan técnico de una historia de usuario, adaptado de la plantilla de Spec Kit."""

    class ContextoTecnico(BaseModel):
        """Lenguaje, almacenamiento y restricciones que condicionan la historia."""

        lenguaje_stack: str = Field(
            description="Lenguaje, versión y frameworks pertinentes"
        )
        datos_almacenamiento: str = Field(
            description="Persistencia o servicios que intervienen; puede indicar «No aplica»"
        )
        restricciones: str = Field(
            description="Condiciones técnicas o de integración que afectan a la historia"
        )

        @field_validator(
            "lenguaje_stack", "datos_almacenamiento", "restricciones", mode="after"
        )
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

    class Componente(BaseModel):
        """Componente o ruta afectada por la implementación."""

        nombre: str = Field(description="Nombre del componente afectado")
        ruta: str = Field(
            default="",
            description="Ruta del componente si se conoce; puede estar vacía",
        )
        responsabilidad: str = Field(
            description="Responsabilidad del componente dentro de la implementación"
        )

        @field_validator("nombre", "responsabilidad", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

        @field_validator("ruta", mode="after")
        @classmethod
        def validar_ruta(cls, valor: str) -> str:
            return valor.strip()

    class Fase(BaseModel):
        """Fase de implementación ordenada por dependencia."""

        nombre: str = Field(
            description="Nombre de la fase, por ejemplo Preparación, Implementación o Verificación"
        )
        descripcion: str = Field(
            description="Cambios o comprobaciones que incluye la fase"
        )

        @field_validator("nombre", "descripcion", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

    historia_id: str = Field(
        description="Identificador de la historia con formato HU-01"
    )
    titulo: str = Field(description="Título breve de la historia")
    resumen: str = Field(
        description="Qué se implementará y cuál es el enfoque técnico elegido"
    )
    contexto_tecnico: ContextoTecnico = Field(
        description="Stack, datos y restricciones técnicas"
    )
    componentes_afectados: list[Componente] = Field(
        description="Componentes o rutas afectados; al menos uno"
    )
    fases: list[Fase] = Field(description="Fases de implementación; al menos una")
    dependencias: list[str] = Field(
        default_factory=list,
        description="Trabajo previo del que depende la implementación; vacía equivale a «Ninguna»",
    )
    verificacion: list[str] = Field(
        description=(
            "Cómo se comprueba cada criterio de aceptación de la especificación; al menos uno"
        )
    )
    supuestos_pendientes: list[str] = Field(
        default_factory=list,
        description="Decisiones técnicas por confirmar; vacía equivale a «Ninguna»",
    )

    @field_validator("historia_id", mode="after")
    @classmethod
    def validar_historia_id(cls, valor: str) -> str:
        return _identificador(
            valor,
            PATRON_HISTORIA,
            "El identificador de historia de usuario debe tener el formato HU-01",
        )

    @field_validator("titulo", "resumen", mode="after")
    @classmethod
    def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
        return _texto_no_vacio(valor, info.field_name or "")

    @field_validator("componentes_afectados", "fases", mode="after")
    @classmethod
    def validar_no_vacias(cls, valores: list, info: ValidationInfo) -> list:
        return _con_elementos(valores, info.field_name or "")

    @field_validator("dependencias", "supuestos_pendientes", mode="after")
    @classmethod
    def validar_listas_opcionales(
        cls, valores: list[str], info: ValidationInfo
    ) -> list[str]:
        return _lista_no_vacia(valores, info.field_name or "", permitir_vacia=True)

    @field_validator("verificacion", mode="after")
    @classmethod
    def validar_verificacion(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "verificacion")

    @model_validator(mode="after")
    def validar_coherencia(self) -> Self:
        nombres = [fase.nombre.lower() for fase in self.fases]
        repetidos = _duplicados(nombres)
        if repetidos:
            raise ValueError(
                "Nombres de fase duplicados (sin distinguir mayúsculas): "
                + ", ".join(repetidos)
            )
        return self


class TareasHistoria(BaseModel):
    """Tareas de una historia de usuario, adaptadas de la plantilla de Spec Kit."""

    class Tarea(BaseModel):
        """Tarea concreta vinculada a uno o varios requisitos."""

        identificador: str = Field(
            description="Identificador de la tarea con formato T001"
        )
        historia_id: str = Field(
            description="Historia a la que pertenece la tarea, por ejemplo HU-01"
        )
        descripcion: str = Field(
            description="Acción concreta de la tarea, con ruta si se conoce"
        )
        requisitos: list[str] = Field(
            description="Requisitos RF que cubre la tarea; al menos uno"
        )
        depende_de: list[str] = Field(
            default_factory=list,
            description="Tareas anteriores de las que depende; vacía equivale a «ninguna»",
        )
        verificacion: str = Field(
            description="Cómo se comprueba que la tarea está completa"
        )

        @field_validator("identificador", mode="after")
        @classmethod
        def validar_identificador(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_TAREA,
                "El identificador de tarea debe tener el formato T001",
            )

        @field_validator("historia_id", mode="after")
        @classmethod
        def validar_historia_id(cls, valor: str) -> str:
            return _identificador(
                valor,
                PATRON_HISTORIA,
                "El identificador de historia de usuario debe tener el formato HU-01",
            )

        @field_validator("descripcion", "verificacion", mode="after")
        @classmethod
        def validar_textos(cls, valor: str, info: ValidationInfo) -> str:
            return _texto_no_vacio(valor, info.field_name or "")

        @field_validator("requisitos", mode="after")
        @classmethod
        def validar_requisitos(cls, valores: list[str]) -> list[str]:
            limpios = _lista_no_vacia(valores, "requisitos")
            return [
                _identificador(
                    valor,
                    PATRON_REQUISITO,
                    "El requisito de una tarea debe tener el formato RF-001",
                )
                for valor in limpios
            ]

        @field_validator("depende_de", mode="after")
        @classmethod
        def validar_dependencias(cls, valores: list[str]) -> list[str]:
            limpios = _lista_no_vacia(valores, "depende_de", permitir_vacia=True)
            return [
                _identificador(
                    valor,
                    PATRON_TAREA,
                    "Cada dependencia debe ser un identificador de tarea con formato T001",
                )
                for valor in limpios
            ]

    class Fase(BaseModel):
        """Fase numerada del documento de tareas."""

        numero: int = Field(ge=1, description="Número de la fase, a partir de 1")
        nombre: str = Field(description="Nombre de la fase, por ejemplo Preparación")
        # Tarea es hermana de Fase: se referencia por su ruta completa como cadena.
        tareas: list["TareasHistoria.Tarea"] = Field(
            description="Tareas de la fase; al menos una"
        )

        @field_validator("nombre", mode="after")
        @classmethod
        def validar_nombre(cls, valor: str) -> str:
            return _texto_no_vacio(valor, "nombre")

        @field_validator("tareas", mode="after")
        @classmethod
        def validar_tareas(cls, valores: list) -> list:
            return _con_elementos(valores, "tareas")

    historia_id: str = Field(
        description="Identificador de la historia con formato HU-01"
    )
    titulo: str = Field(description="Título breve de la historia")
    fases: list[Fase] = Field(description="Fases con sus tareas; al menos una")
    supuestos_pendientes: list[str] = Field(
        default_factory=list,
        description="Dependencias o decisiones por resolver; vacía equivale a «Ninguno»",
    )

    @field_validator("historia_id", mode="after")
    @classmethod
    def validar_historia_id(cls, valor: str) -> str:
        return _identificador(
            valor,
            PATRON_HISTORIA,
            "El identificador de historia de usuario debe tener el formato HU-01",
        )

    @field_validator("titulo", mode="after")
    @classmethod
    def validar_titulo(cls, valor: str) -> str:
        return _texto_no_vacio(valor, "titulo")

    @field_validator("fases", mode="after")
    @classmethod
    def validar_fases(cls, valores: list) -> list:
        return _con_elementos(valores, "fases")

    @field_validator("supuestos_pendientes", mode="after")
    @classmethod
    def validar_supuestos(cls, valores: list[str]) -> list[str]:
        return _lista_no_vacia(valores, "supuestos_pendientes", permitir_vacia=True)

    @model_validator(mode="after")
    def validar_coherencia(self) -> Self:
        numeros = [fase.numero for fase in self.fases]
        if any(
            siguiente <= anterior
            for anterior, siguiente in zip(numeros, numeros[1:], strict=False)
        ):
            raise ValueError(
                "Los números de fase deben ser únicos y estar en orden creciente"
            )

        tareas = self.todas_las_tareas()
        repetidos = _duplicados([tarea.identificador for tarea in tareas])
        if repetidos:
            raise ValueError(
                "Identificadores de tarea duplicados: " + ", ".join(repetidos)
            )

        for tarea in tareas:
            if tarea.historia_id != self.historia_id:
                raise ValueError(
                    f"La tarea {tarea.identificador} pertenece a {tarea.historia_id}, "
                    f"pero el documento es de {self.historia_id}"
                )

        posiciones = {
            tarea.identificador: indice for indice, tarea in enumerate(tareas)
        }
        for indice, tarea in enumerate(tareas):
            for dependencia in tarea.depende_de:
                if dependencia == tarea.identificador:
                    raise ValueError(
                        f"La tarea {tarea.identificador} depende de sí misma"
                    )
                if dependencia not in posiciones:
                    raise ValueError(
                        f"La tarea {tarea.identificador} depende de {dependencia}, "
                        "que no existe en el documento"
                    )
                if posiciones[dependencia] >= indice:
                    raise ValueError(
                        f"La tarea {tarea.identificador} depende de {dependencia}, "
                        "que no es anterior en el orden del documento"
                    )
        return self

    def todas_las_tareas(self) -> list[Tarea]:
        """Devuelve todas las tareas en el orden de aparición del documento."""
        return [tarea for fase in self.fases for tarea in fase.tareas]

    def requisitos_sin_cubrir(
        self, especificacion: EspecificacionHistoria
    ) -> list[str]:
        """Devuelve, ordenados, los requisitos de la especificación que ninguna tarea cubre."""
        cubiertos = self._requisitos_citados()
        return sorted(
            requisito.identificador
            for requisito in especificacion.requisitos_funcionales
            if requisito.identificador not in cubiertos
        )

    def requisitos_desconocidos(
        self, especificacion: EspecificacionHistoria
    ) -> list[str]:
        """Devuelve, ordenados, los requisitos que citan tareas y la especificación no tiene."""
        conocidos = set(especificacion.identificadores_requisitos())
        return sorted(self._requisitos_citados() - conocidos)

    def _requisitos_citados(self) -> set[str]:
        """Reúne los identificadores de requisito que citan las tareas."""
        return {
            requisito
            for tarea in self.todas_las_tareas()
            for requisito in tarea.requisitos
        }


def validar_coherencia_historia(
    prd: PRD,
    especificacion: EspecificacionHistoria,
    plan: PlanHistoria | None = None,
    tareas: TareasHistoria | None = None,
) -> list[str]:
    """Devuelve los problemas de coherencia entre los documentos de una historia.

    La lista está vacía si todo es coherente. No lanza errores.
    """
    problemas: list[str] = []

    historias_prd = {historia.identificador for historia in prd.historias_usuario}
    if especificacion.historia_id not in historias_prd:
        problemas.append(
            f"La historia {especificacion.historia_id} no existe en el PRD"
        )

    ids_documentos = {"la especificación": especificacion.historia_id}
    if plan is not None:
        ids_documentos["el plan"] = plan.historia_id
    if tareas is not None:
        ids_documentos["las tareas"] = tareas.historia_id
    if len(set(ids_documentos.values())) > 1:
        detalle = ", ".join(
            f"{nombre} {valor}" for nombre, valor in ids_documentos.items()
        )
        problemas.append(
            f"El identificador de historia no coincide entre documentos: {detalle}"
        )

    if tareas is not None:
        for requisito in tareas.requisitos_sin_cubrir(especificacion):
            problemas.append(
                f"El requisito {requisito} no está cubierto por ninguna tarea"
            )
        for requisito in tareas.requisitos_desconocidos(especificacion):
            problemas.append(
                f"Las tareas citan el requisito {requisito}, que no existe en la especificación"
            )

    return problemas


MAX_CONSULTAS_POR_TECNOLOGIA = 4
MAX_INTEGRACIONES = 4

ESTADOS_EQUIVALENTES = {
    "confirmada": "confirmada",
    "confirmado": "confirmada",
    "confirmed": "confirmada",
    "decidida": "confirmada",
    "decidido": "confirmada",
    "propuesta": "propuesta",
    "propuesto": "propuesta",
    "proposed": "propuesta",
    "recomendada": "propuesta",
    "recomendado": "propuesta",
    "sugerida": "propuesta",
    "pendiente": "pendiente",
    "pending": "pendiente",
    "sin decidir": "pendiente",
}
EstadoTecnologia = Literal["confirmada", "propuesta", "pendiente"]


def _normalizar_estado(valor: object) -> object:
    """Convierte variantes habituales del estado (género, inglés, sinónimos) al valor admitido."""
    if isinstance(valor, str):
        return ESTADOS_EQUIVALENTES.get(valor.strip().lower(), "pendiente")
    return valor


def _limpiar_textos(valores: list[str]) -> list[str]:
    """Quita espacios, entradas vacías y repetidas (sin distinguir mayúsculas), en orden."""
    vistas: set[str] = set()
    limpias: list[str] = []
    for valor in valores:
        texto = valor.strip()
        if texto and texto.lower() not in vistas:
            vistas.add(texto.lower())
            limpias.append(texto)
    return limpias


class TecnologiasExtraidas(BaseModel):
    """Tecnologías acordadas o propuestas y lo que hay que consultar de cada una.

    Es tolerante con la salida del modelo: normaliza estados, quita consultas vacías o
    repetidas, une tecnologías duplicadas y ordena dando prioridad a las
    confirmadas. No hay máximo de tecnologías: se conservan todas las mencionadas. Los
    máximos de consultas e integraciones también van en el esquema JSON para la decodificación
    guiada.
    """

    class Tecnologia(BaseModel):
        """Tecnología con su estado de decisión y las consultas de búsqueda sobre sus aspectos."""

        nombre: str = Field(
            description="Nombre de la tecnología tal como aparece en la conversación o el PRD"
        )
        estado: EstadoTecnologia = Field(
            description=(
                "confirmada (decidida por el usuario), propuesta (sugerencia) "
                "o pendiente (sin decidir)"
            )
        )
        consultas: list[str] = Field(
            description=(
                "De 1 a 4 frases de búsqueda autocontenidas en español, una por cada aspecto "
                "distinto que hay que consultar de esta tecnología para el producto: función y "
                "capacidades, criterios de elección, configuración y buenas prácticas, "
                "seguridad, pruebas, despliegue u operación, según aplique"
            ),
            json_schema_extra={"minItems": 1, "maxItems": MAX_CONSULTAS_POR_TECNOLOGIA},
        )

        @field_validator("nombre", mode="after")
        @classmethod
        def validar_nombre(cls, valor: str) -> str:
            return _texto_no_vacio(valor, "nombre")

        @field_validator("estado", mode="before")
        @classmethod
        def normalizar_estado(cls, valor: object) -> object:
            return _normalizar_estado(valor)

        @model_validator(mode="after")
        def ajustar_consultas(self) -> Self:
            limpias = _limpiar_textos(self.consultas)[:MAX_CONSULTAS_POR_TECNOLOGIA]
            if not limpias:
                limpias = [
                    f"{self.nombre}: capacidades, criterios de elección y buenas prácticas"
                ]
            self.consultas = limpias
            return self

    tecnologias: list[Tecnologia] = Field(
        default_factory=list,
        description=(
            "Todas las tecnologías mencionadas o necesarias para el producto, sin repetir"
        ),
    )
    integraciones: list[str] = Field(
        default_factory=list,
        description=(
            "De 0 a 4 frases de búsqueda sobre cómo integrar entre sí las tecnologías extraídas"
        ),
        json_schema_extra={"maxItems": MAX_INTEGRACIONES},
    )

    @field_validator("integraciones", mode="after")
    @classmethod
    def ajustar_integraciones(cls, valores: list[str]) -> list[str]:
        return _limpiar_textos(valores)[:MAX_INTEGRACIONES]

    @model_validator(mode="after")
    def ajustar_tecnologias(self) -> Self:
        unidas: dict[str, TecnologiasExtraidas.Tecnologia] = {}
        for tecnologia in self.tecnologias:
            clave = tecnologia.nombre.lower()
            if clave in unidas:
                previa = unidas[clave]
                previa.consultas = _limpiar_textos(
                    previa.consultas + tecnologia.consultas
                )[:MAX_CONSULTAS_POR_TECNOLOGIA]
            else:
                unidas[clave] = tecnologia
        prioridad = {"confirmada": 0, "propuesta": 1, "pendiente": 2}
        ordenadas = sorted(unidas.values(), key=lambda t: prioridad[t.estado])
        self.tecnologias = ordenadas
        return self


FASES_SOLICITABLES = ("ninguna", "producto", "tecnica", "finalizado")
DESCRIPCION_FASE_SOLICITADA = (
    "Fase a la que el usuario pide cambiar explícitamente en su último mensaje: "
    "producto, tecnica, finalizado, o ninguna si no pide cambiar"
)


def _normalizar_fase_solicitada(valor: str) -> str:
    """Normaliza la fase pedida (sin espacios ni mayúsculas) y comprueba que está permitida."""
    normalizado = valor.strip().lower()
    if normalizado not in FASES_SOLICITABLES:
        raise ValueError(
            "La fase solicitada debe ser una de: " + ", ".join(FASES_SOLICITABLES)
        )
    return normalizado


class TurnoConversacion(BaseModel):
    """Respuesta del asistente y fase que el usuario pide explícitamente cambiar, si lo pide."""

    fase_solicitada: str = Field(
        description=(
            "Fase a la que el usuario pide cambiar explícitamente en su último mensaje: "
            "producto, tecnica, finalizado, o ninguna si no pide cambiar"
        )
    )
    respuesta: str = Field(
        default="",
        description=(
            "Respuesta conversacional para el usuario; obligatoria si fase_solicitada es "
            "ninguna (si se pide un cambio de fase, la aplicación muestra un resumen en su lugar)"
        ),
    )

    @field_validator("fase_solicitada", mode="after")
    @classmethod
    def validar_fase(cls, valor: str) -> str:
        return _normalizar_fase_solicitada(valor)

    @model_validator(mode="after")
    def validar_respuesta(self) -> Self:
        self.respuesta = self.respuesta.strip()
        if self.fase_solicitada == "ninguna" and not self.respuesta:
            raise ValueError(
                "La respuesta no puede estar vacía si no se pide un cambio de fase"
            )
        return self


class DeteccionFase(BaseModel):
    """Fase que el usuario pide explícitamente cambiar en su último mensaje, si lo pide."""

    fase_solicitada: str = Field(description=DESCRIPCION_FASE_SOLICITADA)

    @field_validator("fase_solicitada", mode="after")
    @classmethod
    def validar_fase(cls, valor: str) -> str:
        return _normalizar_fase_solicitada(valor)


# Actualización incremental del PRD: plan de cambios, redacción de esos elementos y resumen.
AccionCambio = Literal["añadir", "modificar", "eliminar"]
TipoElementoPRD = Literal[
    "caso_uso", "historia", "introduccion", "objetivos", "aspectos_pendientes"
]
TIPOS_ELEMENTO_PRD: tuple[str, ...] = get_args(TipoElementoPRD)
ACCIONES_CAMBIO: tuple[str, ...] = get_args(AccionCambio)
PATRON_REFERENCIA_PROVISIONAL = r"^nueva_\d+$"
DESCRIPCION_IDENTIFICADOR_CAMBIO = (
    "Para modificar o eliminar: identificador existente (CU-01, HU-03). Para añadir: una "
    "referencia provisional única como nueva_1, nueva_2; una historia nueva puede apuntar a un "
    "caso de uso nuevo usando su referencia provisional. Vacío para introduccion, objetivos y "
    "aspectos_pendientes"
)


def normalizar_referencia(valor: str) -> str:
    """Normaliza un identificador: CU-01 y HU-01 en mayúsculas y nueva_1 en minúsculas."""
    limpio = valor.strip()
    if re.fullmatch(PATRON_REFERENCIA_PROVISIONAL, limpio, re.IGNORECASE):
        return limpio.lower()
    return limpio.upper()


class PlanCambiosPRD(BaseModel):
    """Plan de cambios sobre el PRD vigente: qué añadir, modificar o eliminar, sin contenido."""

    class Cambio(BaseModel):
        """Acción sobre un caso de uso, una historia o una sección del PRD."""

        accion: AccionCambio = Field(
            description="Acción sobre el elemento: añadir, modificar o eliminar"
        )
        tipo: TipoElementoPRD = Field(
            description=(
                "Tipo de elemento: caso_uso, historia, introduccion, objetivos o "
                "aspectos_pendientes"
            )
        )
        identificador: str = Field(
            default="", description=DESCRIPCION_IDENTIFICADOR_CAMBIO
        )
        motivo: str = Field(
            description="Motivo breve del cambio, basado en los mensajes nuevos"
        )

        @field_validator("accion", "tipo", mode="before")
        @classmethod
        def normalizar_texto(cls, valor: object) -> object:
            return valor.strip().lower() if isinstance(valor, str) else valor

        @field_validator("identificador", mode="after")
        @classmethod
        def normalizar_identificador(cls, valor: str) -> str:
            return normalizar_referencia(valor)

        @model_validator(mode="after")
        def vaciar_identificador_en_secciones(self) -> Self:
            if self.tipo not in ("caso_uso", "historia"):
                self.identificador = ""
            return self

    cambios_prd: list[Cambio] = Field(
        default_factory=list,
        description=(
            "Cambios del PRD, uno por elemento y acción; vacía si los mensajes nuevos no "
            "cambian el PRD"
        ),
    )

    @model_validator(mode="after")
    def quitar_cambios_duplicados(self) -> Self:
        vistos: set[tuple[str, str, str]] = set()
        unicos: list[PlanCambiosPRD.Cambio] = []
        for cambio in self.cambios_prd:
            clave = (cambio.accion, cambio.tipo, cambio.identificador)
            if clave not in vistos:
                vistos.add(clave)
                unicos.append(cambio)
        self.cambios_prd = unicos
        return self


class RedaccionPRD(BaseModel):
    """Texto redactado solo para los elementos que indica el plan de cambios.

    Los identificadores pueden ser provisionales (nueva_1); la aplicación les asigna el número
    definitivo. Por eso no se aplican aquí los validadores de patrón del PRD.
    """

    class CasoUsoRedactado(BaseModel):
        """Caso de uso redactado: identificador existente si se modifica, o provisional."""

        identificador: str = Field(
            description=(
                "Identificador existente (CU-01) si el plan lo modifica, o referencia provisional "
                "(nueva_1) si lo añade"
            )
        )
        nombre: str = Field(description="Nombre breve del caso de uso")
        actor: str = Field(
            description="Actor principal que inicia o participa en el caso de uso"
        )
        descripcion: str = Field(
            description="Descripción breve del objetivo del actor en este caso de uso"
        )

        @field_validator("identificador", mode="after")
        @classmethod
        def normalizar_identificador(cls, valor: str) -> str:
            return normalizar_referencia(valor)

    class HistoriaRedactada(BaseModel):
        """Historia redactada: identificador existente si se modifica, provisional si es nueva."""

        identificador: str = Field(
            description=(
                "Identificador existente (HU-01) si el plan lo modifica, o referencia provisional "
                "(nueva_1) si lo añade"
            )
        )
        titulo: str = Field(description="Título breve de la historia")
        caso_uso_asociado: str = Field(
            description=(
                "Identificador CU-01 de un caso de uso existente, o la referencia provisional "
                "(nueva_1) de un caso de uso añadido en el plan"
            )
        )
        enunciado: str = Field(
            description="Frase con la fórmula «Como [usuario], quiero [acción], para [beneficio]»"
        )
        criterios_aceptacion: list[str] = Field(
            description="Entre 3 y 6 criterios verificables que dan la historia por terminada"
        )

        @field_validator("identificador", "caso_uso_asociado", mode="after")
        @classmethod
        def normalizar_identificadores(cls, valor: str) -> str:
            return normalizar_referencia(valor)

    casos_uso_redactados: list[CasoUsoRedactado] = Field(
        default_factory=list,
        description="Solo los casos de uso que el plan añade o modifica; vacía si no hay ninguno",
    )
    historias_redactadas: list[HistoriaRedactada] = Field(
        default_factory=list,
        description="Solo las historias que el plan añade o modifica; vacía si no hay ninguna",
    )
    introduccion_nueva: str = Field(
        default="",
        description="Nueva introducción solo si el plan la modifica; vacía significa sin cambios",
    )
    objetivos_nuevos: list[str] = Field(
        default_factory=list,
        description="Lista completa de objetivos solo si el plan los modifica; vacía sin cambios",
    )
    aspectos_pendientes_nuevos: list[str] = Field(
        default_factory=list,
        description=(
            "Lista completa y actualizada de aspectos pendientes si el plan los modifica (vacía "
            "si ya no queda ninguno); si el plan no los incluye, se ignora"
        ),
    )


class ResumenCambios(BaseModel):
    """Qué cambió en el PRD en una actualización, para informar en el chat."""

    modificados: list[str] = Field(
        default_factory=list, description="Identificadores de los elementos modificados"
    )
    anadidos: list[str] = Field(
        default_factory=list,
        description="Identificadores asignados a los elementos nuevos",
    )
    eliminados: list[str] = Field(
        default_factory=list, description="Identificadores de los elementos eliminados"
    )
    secciones: list[str] = Field(
        default_factory=list,
        description=(
            "Secciones que cambian de contenido, por ejemplo introducción u objetivos, o "
            "reglas de desarrollo en el documento técnico"
        ),
    )
    sin_cambios: int = Field(
        default=0,
        ge=0,
        description=(
            "Número de elementos que no cambian: casos de uso e historias del PRD, o "
            "tecnologías del documento técnico"
        ),
    )
    motivos: dict[str, str] = Field(
        default_factory=dict,
        description="Motivo de cada cambio, por identificador final del elemento",
    )
    modo: str = Field(
        default="incremental",
        description="incremental si se aplicó el plan; completo si se regeneró el PRD",
    )

    def hay_cambios(self) -> bool:
        """Indica si la actualización cambió algo del PRD."""
        return bool(
            self.modificados or self.anadidos or self.eliminados or self.secciones
        )


# Actualización incremental del documento técnico: plan de cambios, redacción y postproceso.
TipoElementoDocumento = Literal[
    "tecnologia",
    "contexto_restricciones",
    "organizacion_integracion",
    "reglas_desarrollo",
    "decisiones_pendientes",
]
TIPOS_ELEMENTO_DOCUMENTO: tuple[str, ...] = get_args(TipoElementoDocumento)


class PlanCambiosDocumento(BaseModel):
    """Plan de cambios sobre el documento técnico vigente, sin contenido."""

    class Cambio(BaseModel):
        """Acción sobre una tecnología o una sección del documento técnico."""

        accion: AccionCambio = Field(
            description="Acción sobre el elemento: añadir, modificar o eliminar"
        )
        tipo: TipoElementoDocumento = Field(
            description=(
                "Tipo de elemento: tecnologia, contexto_restricciones, organizacion_integracion, "
                "reglas_desarrollo o decisiones_pendientes"
            )
        )
        identificador: str = Field(
            default="",
            description=(
                "Para tecnologia: su nombre tal como aparece en el documento (en una adición, el "
                "nombre nuevo). Vacío para las secciones"
            ),
        )
        motivo: str = Field(
            description="Motivo breve del cambio, basado en los mensajes nuevos"
        )

        @field_validator("accion", "tipo", mode="before")
        @classmethod
        def normalizar_texto(cls, valor: object) -> object:
            return valor.strip().lower() if isinstance(valor, str) else valor

        @field_validator("identificador", mode="after")
        @classmethod
        def limpiar_identificador(cls, valor: str) -> str:
            return valor.strip()

        @model_validator(mode="after")
        def vaciar_identificador_en_secciones(self) -> Self:
            if self.tipo != "tecnologia":
                self.identificador = ""
            return self

    cambios_documento: list[Cambio] = Field(
        default_factory=list,
        description=(
            "Cambios del documento técnico, uno por elemento y acción; vacía si los mensajes "
            "nuevos no cambian el documento"
        ),
    )

    @model_validator(mode="after")
    def quitar_cambios_duplicados(self) -> Self:
        vistos: set[tuple[str, str, str]] = set()
        unicos: list[PlanCambiosDocumento.Cambio] = []
        for cambio in self.cambios_documento:
            clave = (cambio.accion, cambio.tipo, cambio.identificador.lower())
            if clave not in vistos:
                vistos.add(clave)
                unicos.append(cambio)
        self.cambios_documento = unicos
        return self


class RedaccionDocumento(BaseModel):
    """Texto redactado solo para los elementos que indica el plan de cambios."""

    class TecnologiaRedactada(BaseModel):
        """Tecnología redactada con su estado normalizado, como en la extracción inicial."""

        nombre: str = Field(
            description="Nombre de la tecnología, tal como figura en el plan"
        )
        funcion: str = Field(description="Función que cumple dentro del producto")
        justificacion: str = Field(
            description="Motivo de la elección, basado en el corpus o en las restricciones"
        )
        estado: EstadoTecnologia = Field(
            description=(
                "confirmada (decidida por el usuario), propuesta (sugerencia) "
                "o pendiente (sin decidir)"
            )
        )
        categoria: str = Field(
            default="general",
            description="Área: lenguaje, backend, frontend, base de datos, infraestructura...",
        )

        @field_validator("estado", mode="before")
        @classmethod
        def normalizar_estado(cls, valor: object) -> object:
            return _normalizar_estado(valor)

        @field_validator("categoria", mode="after")
        @classmethod
        def categoria_por_defecto(cls, valor: str) -> str:
            return valor.strip() or "general"

    class FuenteRedactada(BaseModel):
        """Fuente nueva del corpus que respalda lo redactado."""

        fuente: str = Field(
            description="Ruta del documento del corpus citado, tal como aparece"
        )
        uso: str = Field(description="Qué aporta esa fuente a la propuesta técnica")

    tecnologias_redactadas: list[TecnologiaRedactada] = Field(
        default_factory=list,
        description="Solo las tecnologías que el plan añade o modifica; vacía si no hay ninguna",
    )
    contexto_restricciones_nuevo: str = Field(
        default="",
        description="Nuevo contexto y restricciones solo si el plan lo modifica; vacío sin cambios",
    )
    organizacion_integracion_nueva: str = Field(
        default="",
        description=(
            "Nueva organización e integración solo si el plan la modifica; vacía sin cambios"
        ),
    )
    reglas_desarrollo_nuevas: list[str] = Field(
        default_factory=list,
        description="Lista completa de reglas solo si el plan las modifica; vacía sin cambios",
    )
    decisiones_pendientes_nuevas: list[str] = Field(
        default_factory=list,
        description=(
            "Lista completa y actualizada de decisiones pendientes si el plan las modifica "
            "(vacía si ya no queda ninguna); si el plan no las incluye, se ignora"
        ),
    )
    fuentes_nuevas: list[FuenteRedactada] = Field(
        default_factory=list,
        description="Fuentes nuevas del corpus para lo redactado; vacía si no hay ninguna",
    )
