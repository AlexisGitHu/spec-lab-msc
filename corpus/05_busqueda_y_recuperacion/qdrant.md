# Qdrant

| Campo | Información |
|---|---|
| Categoría | Motor de búsqueda y almacenamiento vectorial |
| Ámbitos | Recuperación semántica, recomendación y RAG |
| Referencia | Documentación oficial; verificar versión, cliente y modalidad |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Qdrant es un motor que almacena representaciones vectoriales y permite recuperar información mediante similitud y filtros**. Un punto representa un registro con identificador, vectores y, cuando corresponda, atributos asociados.

Una **colección** agrupa puntos con una configuración definida. El **payload** contiene metadatos, como origen, categoría o permisos. Deben configurarse de forma compatible dimensión, métrica y representaciones utilizadas. [Colecciones de Qdrant](https://qdrant.tech/documentation/manage-data/collections/).

Un **embedding** es una representación numérica producida por un modelo. La proximidad entre embeddings expresa semejanza según ese modelo; no verifica la verdad ni la autorización del contenido.

## 2. Capacidades y papel en una solución

Qdrant puede proporcionar un servicio especializado de recuperación.

| Necesidad | Función posible |
|---|---|
| Búsqueda | Localizar elementos próximos a una consulta vectorial. |
| Filtrado | Restringir resultados mediante atributos. |
| Recomendación | Recuperar elementos similares a referencias. |
| RAG | Aportar contenido para construir el contexto de un generador. |

Los filtros y los índices de payload pueden influir en eficiencia y resultados. El índice vectorial y los índices de atributos resuelven necesidades diferentes. [Filtrado por metadatos](https://qdrant.tech/course/beginners/module-2/payload-filtering/).

## 3. Criterios de elección y limitaciones

Estas orientaciones son recomendaciones del corpus:

- Evaluarlo cuando se necesite búsqueda vectorial con filtros y una operación de servicio definida.
- Comparar despliegue propio y gestionado según recursos, seguridad y mantenimiento.
- Contrastar calidad, latencia y coste con ChromaDB u otras alternativas usando datos representativos.
- Valorar una extensión del gestor existente si evita otro servicio sin incumplir requisitos.

No existe una superioridad universal por producto. Deben medirse tamaño, dimensión, filtros y concurrencia. Cambiar el modelo de embeddings puede exigir recalcular representaciones aunque conserve la dimensión. Una base vectorial no sustituye todas las transacciones ni consultas de una base de datos de negocio.

## 4. Convenciones y herramientas

Las convenciones deben mantener correspondencia entre datos y consultas:

- Identificadores y esquema de payload.
- Modelo de embeddings, revisión y preprocesamiento.
- Métrica y configuración por representación vectorial.
- Cliente y API compatibles con el servidor.
- Políticas de actualización, eliminación y recuperación.

La **unidad de recuperación** es el contenido devuelto como resultado. Puede ser un documento completo si cabe en los modelos utilizados y tiene coherencia temática. No es obligatorio dividir todos los documentos en fragmentos.

## 5. Buenas prácticas

Estas recomendaciones buscan controlar resultados y exposición:

- Mantener consultas y documentos en espacios vectoriales compatibles.
- Conservar contenido o referencias recuperables y procedencia verificable.
- Indexar atributos utilizados frecuentemente para filtrar cuando resulte adecuado.
- Retirar registros obsoletos y comprobar actualizaciones.
- Evaluar recuperación con consultas y resultados relevantes conocidos.
- Aplicar permisos desde un componente de confianza antes de entregar información al usuario o generador.
- Configurar autenticación, cifrado y acceso de red según el despliegue.

La instalación propia y el servicio gestionado no tienen necesariamente los mismos valores de seguridad. No debe exponerse una instancia suponiendo que está protegida. [Seguridad de Qdrant](https://qdrant.tech/documentation/security/).

## 6. Integración y operación

Una **instantánea o snapshot** es una copia del estado que puede utilizarse en procedimientos de recuperación. Su alcance depende de la modalidad y los componentes incluidos; debe probarse la restauración. [Snapshots](https://qdrant.tech/documentation/operations/snapshots/).

La aplicación coordina indexación, embeddings, búsqueda y generación. Debe concretar credenciales, tiempos de espera, copias y recursos. Qdrant no obliga a utilizar agentes ni decide cuándo consultar: esa política pertenece al código o al flujo diseñado.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar el motor y especificar despliegue, versiones, colecciones, embeddings, filtros, permisos y evaluación.

También se definirán actualización, borrado, restauración y capacidad prevista. Las fuentes oficiales describen mecanismos; la elección frente a otros motores es una recomendación que necesita evidencia de calidad y coste para la solución concreta.
