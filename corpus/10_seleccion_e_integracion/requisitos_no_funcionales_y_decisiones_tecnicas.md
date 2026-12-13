# Requisitos no funcionales y decisiones técnicas

| Campo | Información |
|---|---|
| Categoría | Selección tecnológica y calidad del sistema |
| Ámbitos | Aplicaciones, automatizaciones, datos y sistemas de IA |
| Referencia | Criterios de calidad, objetivos de servicio y registros de decisión |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

Un **requisito no funcional es una condición de calidad o una restricción bajo la que debe operar una solución**. Puede referirse a rendimiento, disponibilidad, seguridad, accesibilidad, mantenimiento, coste o entorno de ejecución.

Una **decisión técnica** es una elección sobre la construcción o funcionamiento del sistema. Debe relacionar necesidades con alternativas y consecuencias. Un **registro de decisión arquitectónica, o ADR**, documenta contexto, decisión y consecuencias de una elección relevante. [Proceso ADR de AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html).

Los requisitos no funcionales no sustituyen los funcionales: conocer lo que el sistema debe hacer sigue siendo necesario para elegir tecnologías.

## 2. Capacidades y papel en una solución

Estos requisitos permiten comparar opciones con criterios verificables, en lugar de seleccionar un conjunto de tecnologías por costumbre.

| Dimensión | Qué debe concretarse |
|---|---|
| Rendimiento | Operación, volumen, concurrencia y tiempo aceptable. |
| Disponibilidad y recuperación | Interrupción admisible y pérdida de datos tolerable. |
| Seguridad | Actores, recursos y controles necesarios. |
| Mantenimiento | Responsables, pruebas y cambios previsibles. |
| Coste | Recursos, servicios y esfuerzo operativo. |
| Accesibilidad | Usuarios, interacciones y criterios de comprobación. |
| Reproducibilidad | Datos, versiones, parámetros y condiciones de ejecución. |

El equilibrio entre calidad, coste y operación aparece en marcos como [Well-Architected de Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/pillars). Sus categorías pueden orientar el análisis sin obligar a utilizar Azure.

## 3. Criterios de elección y limitaciones

Los requisitos deben expresar una necesidad y las condiciones en que se verificará. Palabras como «rápido», «seguro» o «escalable» resultan insuficientes por sí solas.

Un **indicador de servicio** es una medida observada; un **objetivo de servicio** fija el nivel deseado para esa medida. Deben definirse población, periodo y forma de cálculo. [Objetivos de servicio de Google SRE](https://sre.google/sre-book/service-level-objectives/).

Como ejemplo de formulación, puede acordarse un tiempo máximo para un porcentaje de solicitudes bajo una carga determinada. Las cifras deben proceder de necesidades y pruebas; no deben inventarse para completar el documento.

En modelos de IA deben distinguirse tiempo y coste de ejecución de calidad predictiva o utilidad de las respuestas. Una infraestructura disponible no garantiza un modelo adecuado.

## 4. Referencias y convenciones

Las convenciones ayudan a convertir necesidades en criterios de aceptación:

- Indicadores y objetivos de servicio cuando exista un servicio continuado.
- ADR para decisiones relevantes y revisables.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) cuando se definan criterios de accesibilidad web.
- Guías de seguridad aplicables al contexto.
- Métricas y conjuntos de evaluación adecuados cuando intervengan modelos.

No todas las referencias son obligatorias para todos los sistemas. Debe indicarse qué se adopta, su alcance y cómo se comprobará.

## 5. Buenas prácticas

Estas recomendaciones del corpus mantienen la selección proporcionada:

- Separar obligaciones, preferencias y recomendaciones.
- Identificar quién necesita cada requisito y qué impacto tendría incumplirlo.
- Priorizar requisitos antes de comparar productos.
- Documentar alternativas y costes, incluidos los de operación y aprendizaje.
- Probar los supuestos que puedan invalidar una elección.
- Evitar servicios, bases de datos o arquitecturas distribuidas sin una necesidad concreta.
- Registrar contradicciones y cuestiones pendientes en vez de resolverlas con suposiciones ocultas.

Un **compromiso de diseño** es una elección que mejora un aspecto a costa de otro. Más redundancia puede aumentar costes; mayor precisión puede incrementar tiempo de cálculo. La decisión debe hacer visibles esas consecuencias.

## 6. Integración con el diseño técnico

La **trazabilidad** relaciona requisitos, decisiones y evidencias. Cada tecnología seleccionada debe justificar qué necesidad satisface y cómo se integrará con las demás.

Un requisito de acceso local, recursos limitados o confidencialidad puede condicionar modelos, almacenamiento y proveedores. La compatibilidad entre componentes debe comprobarse para versiones y modalidades concretas; una comparación abstracta no basta.

## 7. Decisiones para el documento técnico

El documento debe registrar requisito, prioridad, criterio de aceptación, alternativa elegida, justificación, limitaciones y evidencia prevista.

Si falta información, se anotará qué dato se necesita y qué decisión depende de él. Los criterios de selección de esta ficha son síntesis del corpus; los marcos y estándares citados se aplican dentro de su alcance y no sustituyen el análisis del problema.
