# ChromaDB

| Campo | Información |
|---|---|
| Categoría | Almacenamiento y recuperación vectorial |
| Ámbitos | Búsqueda semántica, experimentación y sistemas RAG |
| Referencia | Documentación de Chroma; fijar cliente, servidor y modalidad |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**ChromaDB, también denominado Chroma, es un sistema para almacenar y recuperar información mediante embeddings, documentos y metadatos**. Un embedding es una representación numérica producida por un modelo; los metadatos describen atributos como fuente, tema o fecha.

Una **colección** agrupa registros consultables. Cada registro puede asociar un identificador, un vector, contenido y atributos. Chroma permite combinar recuperación y filtros, pero no evalúa por sí mismo la veracidad de las fuentes. [Introducción oficial](https://docs.trychroma.com/docs/overview/introduction).

## 2. Capacidades y papel en una solución

Chroma puede proporcionar el componente de recuperación de un sistema sin encargarse de generar su respuesta final.

| Necesidad | Función posible |
|---|---|
| Búsqueda semántica | Localizar contenido próximo a una consulta. |
| RAG | Recuperar contexto para un modelo generativo. |
| Filtrado | Restringir registros mediante atributos disponibles. |
| Experimentación | Comparar representaciones y configuraciones de recuperación. |

La operación `query` busca por similitud; `get` recupera registros sin esa ordenación. Si se proporcionan textos, debe existir una función de embeddings configurada; también pueden enviarse vectores calculados previamente. La dimensión de consulta debe coincidir con la colección, aunque esa coincidencia no garantiza compatibilidad semántica. [Consulta y recuperación](https://docs.trychroma.com/docs/querying-collections/query-and-get).

## 3. Criterios de elección y limitaciones

La modalidad debe corresponder al entorno previsto:

- Cliente efímero: pruebas cuyos datos pueden perderse al terminar.
- Cliente persistente local: desarrollo y pruebas con almacenamiento en disco.
- Servicio: acceso mediante clientes a una instancia de servidor o modalidad gestionada.

La documentación recomienda una instancia respaldada por servidor para producción. Persistir archivos localmente no resuelve por sí solo acceso concurrente, seguridad o recuperación. [Clientes de Chroma](https://docs.trychroma.com/reference/python/client).

Como criterio del corpus, conviene evaluar Chroma cuando facilite la integración de la recuperación requerida. Debe compararse con alternativas si se necesitan garantías operativas, filtros o escalado específicos. No debe seleccionarse si basta una consulta exacta o si no hay una necesidad de búsqueda.

## 4. Estándares, convenciones y herramientas

Las **convenciones de colección** son acuerdos necesarios para que indexación y consulta sean compatibles. Se declararán:

- Identificadores estables y esquema de metadatos.
- Modelo, revisión y configuración de embeddings.
- Dimensión, métrica y parámetros de índice pertinentes.
- Versiones compatibles de cliente y servidor.
- Procedimiento de actualización y reconstrucción.

La configuración y los índices dependen de la modalidad. Debe consultarse la [referencia de colecciones](https://docs.trychroma.com/docs/collections/configure), sin asumir que todos los cambios pueden realizarse sobre una colección existente.

## 5. Buenas prácticas

Estas recomendaciones del corpus buscan conservar correspondencia entre fuentes y registros:

- Separar indexación de consultas ordinarias.
- Conservar procedencia y fecha junto al contenido.
- Evitar duplicados mediante identificadores y detección de cambios.
- Actualizar o eliminar registros cuando cambie su fuente.
- Verificar persistencia mediante reinicio y recuperación.
- Evaluar preguntas representativas antes de ajustar resultados o umbrales.
- Aplicar permisos desde un componente de confianza; un filtro enviado libremente por el cliente no constituye autorización.

Una **unidad de recuperación** es el contenido asociado al resultado. Puede ser un Markdown completo si cabe en el modelo de embeddings y mantiene coherencia temática. También debe caber, junto a otros resultados, en el contexto del generador.

## 6. Integración con otras tecnologías

La **función de embeddings** transforma entradas en vectores. Puede utilizar recursos locales o un proveedor externo; deben explicitarse coste, disponibilidad y tratamiento de datos.

La aplicación o una biblioteca de integración coordina embeddings, consultas y modelo generativo. Chroma no obliga a utilizar agentes, un framework concreto ni recuperación en cada turno. La autenticación, las copias y los límites de acceso deben verificarse para la versión y modalidad elegidas.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe concretar modalidad, versiones, colección, embeddings, metadatos, unidad de recuperación, filtros y evaluación.

También se definirán actualización, borrado, acceso, copias y comportamiento cuando no aparezca evidencia suficiente. Las referencias oficiales fundamentan las capacidades; la conveniencia de cada configuración es una decisión del proyecto apoyada en pruebas.
