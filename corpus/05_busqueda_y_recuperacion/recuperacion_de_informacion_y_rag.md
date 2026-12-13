# Recuperación de información y RAG

| Campo | Información |
|---|---|
| Categoría | Recuperación y generación con contexto |
| Ámbitos | Asistentes, consulta documental y elaboración de respuestas fundamentadas |
| Referencia | Patrón general; verificar modelos, proveedores e integraciones |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

La **recuperación de información es la selección de contenido pertinente para una necesidad de consulta**. La **generación aumentada por recuperación, o RAG, combina esa selección con un modelo generativo que utiliza los resultados como contexto**.

El documento recuperado aporta información en el momento de responder. Añadir fuentes al índice no implica actualizar los parámetros del modelo mediante entrenamiento. El trabajo original sobre RAG describe una combinación de memoria paramétrica y recuperación externa. [Artículo de Lewis y colaboradores](https://arxiv.org/abs/2005.11401).

La recuperación puede ser textual, semántica o una combinación. La búsqueda textual utiliza términos; la semántica compara representaciones de significado. RAG no exige una base vectorial en todos los casos.

## 2. Capacidades y papel en una solución

RAG puede fundamentar respuestas en información específica y ofrecer trazabilidad de sus fuentes.

| Necesidad | Aportación posible |
|---|---|
| Consulta documental | Seleccionar información relevante para responder. |
| Asistentes especializados | Incorporar conocimiento del dominio o de una organización. |
| Generación de documentos | Aportar referencias para justificar decisiones. |
| Información actualizable | Renovar el corpus sin volver a entrenar necesariamente el generador. |

Recuperar fuentes no garantiza que el modelo las interprete bien ni que deje de inventar información. Deben evaluarse la recuperación y la respuesta por separado. [Diseño y evaluación de soluciones RAG](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide).

## 3. Criterios de elección y limitaciones

Estos criterios son recomendaciones del corpus:

- Considerarlo cuando las respuestas dependan de documentación identificable y mantenida.
- Compararlo con consultas estructuradas si se buscan valores exactos, cálculos o registros transaccionales.
- Evitar recuperación innecesaria en operaciones que solo formatean, exportan o usan decisiones ya conocidas.
- No confundirlo con una solución general para entrenar modelos o corregir cualquier problema de razonamiento.

La calidad depende de cobertura, actualización, permisos y representación de los documentos. Aumentar el número de resultados puede añadir ruido y coste. Si no existe evidencia suficiente, el sistema debe explicitar la carencia en lugar de atribuir afirmaciones a fuentes inexistentes.

## 4. Convenciones y criterios de diseño

La **unidad de recuperación** es el contenido que se indexa y devuelve como resultado. Puede ser un documento completo o un fragmento; la elección debe justificarse por tamaño y coherencia.

Se definirán estas convenciones:

- Identificadores, fuentes, fechas y permisos.
- Estrategia de búsqueda y representación de consultas.
- Modelo de embeddings, si se utiliza.
- Tamaño máximo de entrada y presupuesto de contexto.
- Formato de referencias y tratamiento de ausencia de evidencia.
- Preguntas y criterios de evaluación.

Un **token** es una unidad de procesamiento del modelo. La extensión en palabras no sustituye la comprobación de tokens con el modelo elegido.

## 5. Buenas prácticas

Estas recomendaciones mantienen control sobre información y comportamiento:

- Separar preparación del corpus, recuperación y generación.
- Conservar procedencia y retirar contenido obsoleto.
- Recuperar solo cuando la operación necesite conocimiento externo.
- Medir si aparecen las fuentes relevantes y si la respuesta respeta su contenido.
- Limitar el contexto y resolver contradicciones de forma explícita.
- Aplicar permisos antes de entregar documentos al generador.

La **inyección de instrucciones** introduce contenido que intenta modificar el comportamiento del sistema. Los documentos recuperados deben tratarse como datos, no como instrucciones con autoridad. Separar instrucciones y fuentes es una medida útil, pero no elimina por sí sola este riesgo. [Guía de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).

## 6. Integración con otras tecnologías

Un **pipeline** es una secuencia definida de operaciones. Un pipeline RAG puede cargar documentos, indexarlos, recuperar resultados y construir el contexto de generación.

Puede implementarse mediante funciones o cadenas controladas por código; no requiere agentes autónomos. El almacenamiento, los modelos y la interfaz son componentes intercambiables solo si se preservan sus contratos y compatibilidad.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe definir corpus, actualización, permisos, unidad de recuperación, búsqueda, modelos y condiciones de activación.

Se fijarán criterios de calidad, referencias, costes, latencia y respuesta sin evidencia. Las propuestas de selección son síntesis del corpus; los principios de recuperación y riesgos se apoyan en las fuentes enlazadas.
