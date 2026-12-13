# Fundamentos y selección de bases de datos vectoriales

| Campo | Información |
|---|---|
| Categoría | Búsqueda y recuperación |
| Ámbitos | Similitud, recomendación y recuperación semántica |
| Referencia | Principios generales; capacidades dependientes de producto y versión |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

Una **base de datos vectorial es un sistema que almacena vectores y permite recuperar registros según una medida de similitud o distancia**. Esta capacidad también puede ofrecerse como extensión de otro gestor.

Un **embedding** es una representación numérica producida por un modelo para relacionar elementos en un espacio vectorial. Puede representar textos, imágenes u otros datos. Los **metadatos** son atributos asociados, como procedencia, fecha o permisos. [Fundamentos de Qdrant](https://qdrant.tech/documentation/overview/).

La similitud representa proximidad según el modelo y la métrica; no demuestra que un contenido sea correcto ni pertinente para una decisión concreta.

## 2. Capacidades y papel en una solución

La recuperación vectorial puede localizar información cuyo significado sea próximo a una consulta aunque no comparta sus palabras.

| Necesidad | Aportación posible |
|---|---|
| Búsqueda semántica | Recuperar contenido por semejanza de significado. |
| Recomendación | Encontrar elementos próximos a una referencia. |
| RAG | Seleccionar información para contextualizar una respuesta generada. |
| Similitud multimodal | Relacionar datos cuando el modelo represente las modalidades necesarias. |

No sustituye automáticamente una base transaccional, una consulta exacta o una búsqueda por identificador. Un sistema puede combinar estos mecanismos.

## 3. Criterios de elección y limitaciones

La selección debe considerar calidad, volumen, filtros, concurrencia y operación. Esta comparación es una orientación del corpus, no una clasificación absoluta:

| Opción | Cuándo evaluarla |
|---|---|
| ChromaDB | Integración de recuperación y experimentación; comprobar modalidad y requisitos operativos. |
| Qdrant | Servicio especializado con búsqueda vectorial y filtros; evaluar despliegue y administración. |
| PostgreSQL con pgvector | Integración de vectores con datos ya gestionados en PostgreSQL. |
| Búsqueda exacta o textual | Cuando predominan identificadores, términos precisos o un corpus que no necesita similitud semántica. |

Las capacidades se describen en [Chroma](https://docs.trychroma.com/docs/overview/introduction), [Qdrant](https://qdrant.tech/documentation/overview/) y [pgvector](https://github.com/pgvector/pgvector). La elección debe comprobarse con datos representativos.

La **búsqueda aproximada** reduce el coste de localizar vecinos a cambio de poder omitir resultados. El número de resultados solicitado no garantiza relevancia. Cambiar el modelo de embeddings puede exigir recalcular el índice, aunque conserve la misma dimensión.

## 4. Estándares, convenciones y herramientas

No existe un contrato universal que haga intercambiables todos los motores. Deben declararse:

- Modelo de embeddings, revisión y preprocesamiento.
- Dimensión, métrica y normalización, cuando proceda.
- Esquema de metadatos e identificadores estables.
- Política de actualización, borrado y reconstrucción.
- Consultas de evaluación y criterio de calidad.

Las unidades de contenido deben caber en el límite del modelo de embeddings. Un máximo de palabras no equivale a un máximo de tokens.

## 5. Buenas prácticas

Estas recomendaciones permiten mantener una recuperación evaluable:

- Generar consultas y documentos con representaciones compatibles.
- Conservar texto, identificador y procedencia para interpretar los resultados.
- Aplicar restricciones de acceso antes de entregar contenido al generador.
- Comparar resultados con preguntas y documentos relevantes conocidos.
- Evitar umbrales de similitud universales: dependen de modelo, métrica y datos.
- Detectar cambios y documentos eliminados para no recuperar información obsoleta.

La **unidad de recuperación** es el contenido devuelto como resultado. Puede ser un documento completo si su tamaño y coherencia lo permiten; fragmentar es una decisión, no una obligación.

## 6. Integración con otras tecnologías

La **indexación** prepara representaciones y registros; la **consulta** busca entre ellos. Son procesos distintos y pueden ejecutarse con frecuencias diferentes.

La aplicación decide cuándo recuperar, qué filtros aplicar y cómo utilizar los resultados. La base vectorial no decide por sí sola qué fuentes son fiables ni redacta la respuesta final.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar la necesidad de similitud y concretar motor, despliegue, embeddings, unidad de recuperación, metadatos, filtros, actualización y evaluación.

También se estimarán memoria, almacenamiento, latencia y costes externos. Si una búsqueda más sencilla cumple los requisitos, debe mantenerse como alternativa. Las recomendaciones de elección son síntesis del corpus apoyadas en las capacidades oficiales enlazadas.
