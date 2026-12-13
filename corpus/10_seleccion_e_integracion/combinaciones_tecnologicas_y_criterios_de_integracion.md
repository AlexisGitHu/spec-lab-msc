# Combinaciones tecnológicas y criterios de integración

| Campo | Información |
|---|---|
| Categoría | Selección y arquitectura de soluciones |
| Ámbitos | Aplicaciones, automatización, datos e inteligencia artificial |
| Referencia | Capacidades y contratos de los componentes; validar versiones |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

Una **combinación tecnológica es un conjunto de herramientas con responsabilidades complementarias dentro de una solución**. La **integración** define cómo intercambian datos, coordinan operaciones y gestionan errores.

Una combinación válida debe satisfacer requisitos y ser operable por el equipo. La popularidad de sus componentes no garantiza que sus versiones, licencias, recursos o modalidades sean compatibles.

Un **contrato** establece operaciones, formatos y comportamientos entre componentes. Puede corresponder a una llamada local, una API o un intercambio de archivos; separar responsabilidades no exige siempre separar servicios.

## 2. Capacidades y papel en una solución

Las siguientes combinaciones son ejemplos orientativos del corpus, no recetas obligatorias:

| Necesidad | Combinación que podría evaluarse |
|---|---|
| Automatización local | Python y biblioteca estándar; almacenamiento adicional solo si hace falta. |
| Aplicación web integrada | Django, plantillas y gestor relacional compatible. |
| Interfaz y API separadas | React o Vue, API con FastAPI o Express y persistencia justificada. |
| Asistente documental | Modelo generativo, recuperación, embeddings si proceden y ChromaDB o Qdrant. |
| Entrenamiento de modelos | Python, framework especializado, gestión de datos, evaluación y recursos adecuados. |

Las capacidades de [Django](https://docs.djangoproject.com/en/5.2/intro/overview/) y [FastAPI](https://fastapi.tiangolo.com/features/) ilustran alternativas de integración. La tabla no acredita compatibilidad de cualquier versión ni sustituye la elección específica de un framework de entrenamiento.

## 3. Criterios de elección y limitaciones

La selección debe comenzar por las responsabilidades necesarias:

- Identificar operaciones, datos y actores antes de proponer herramientas.
- Comprobar si una solución integrada evita coordinación innecesaria.
- Separar componentes cuando lo justifiquen recursos, seguridad, cambios o despliegue.
- Comparar experiencia, mantenimiento, coste y capacidad de recuperación.
- Evitar duplicar bases de datos, frameworks o lenguajes sin una función concreta.

Una **dependencia operativa** es la necesidad de que otro componente esté disponible para completar una operación. Cada servicio añadido introduce fallos y costes potenciales, aunque reduzca trabajo de implementación.

## 4. Convenciones y referencias

Los acuerdos deben hacer verificable la combinación:

- Matriz de versiones, plataformas y modalidades compatibles.
- Contratos de API documentados, por ejemplo mediante [OpenAPI](https://spec.openapis.org/oas/latest.html).
- Formatos, unidades, identificadores y política de errores.
- Convenciones de configuración, secretos y actualización.
- Registros de decisiones relevantes con alternativas y consecuencias.

Un **ADR** es un registro de decisión arquitectónica. Puede documentar por qué se elige una combinación y en qué condiciones debería revisarse. [Proceso ADR de AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html).

## 5. Buenas prácticas

Estas recomendaciones del corpus mantienen la integración proporcionada:

- Asignar una responsabilidad clara a cada componente.
- Elegir una fuente de referencia para cada dato y definir sincronización si hay copias.
- Probar una operación representativa de extremo a extremo antes de ampliar la solución.
- Definir tiempos de espera, reintentos y tratamiento de resultados incompletos.
- Evitar que un fallo externo se interprete como éxito.
- Medir coste y latencia de la combinación, no solo de cada parte.
- Mantener alternativas cuando una dependencia no esté suficientemente evaluada.

La **idempotencia** permite repetir una operación sin añadir efectos distintos de los previstos inicialmente. Debe diseñarse cuando los reintentos puedan duplicar acciones sensibles.

## 6. Datos, modelos y recuperación

Un **pipeline** es una secuencia definida de procesamiento. Puede combinar componentes locales y externos sin introducir una interfaz o API en cada paso.

En IA deben diferenciarse entrenamiento, inferencia y recuperación documental. Una base vectorial no entrena automáticamente una red neuronal; un servidor de API no determina la calidad del modelo. RAG incorpora información recuperada a la generación y requiere evaluar esa interacción. [Referencia original de RAG](https://arxiv.org/abs/2005.11401).

Se comprobarán recursos, privacidad de datos y límites de entrada de cada modelo. La elección debe reconocer qué capacidades faltan por fundamentar.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe relacionar requisito, componente, responsabilidad, contrato, versión y justificación.

Se documentarán alternativas, costes, riesgos, pruebas y cuestiones pendientes. Si un componente no responde a una necesidad, debe reconsiderarse. Las combinaciones de esta ficha son propuestas del corpus apoyadas en capacidades documentadas, no recomendaciones universales para todos los proyectos.
