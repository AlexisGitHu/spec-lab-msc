# Fundamentos y selección de bases de datos

| Campo | Información |
|---|---|
| Categoría | Persistencia y selección tecnológica |
| Ámbitos | Aplicaciones, servicios, datos y sistemas de IA |
| Referencia | Principios generales; capacidades dependientes del motor y versión |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

Una **base de datos es un conjunto organizado de información**. Un **sistema gestor de bases de datos** es el software que permite almacenarla, consultarla y controlar su acceso.

La **persistencia** conserva información más allá de la ejecución de un proceso. El **modelo de datos** determina cómo se representa y relaciona esa información. Elegir un gestor y diseñar el modelo son decisiones diferentes.

Una **transacción** agrupa operaciones con garantías definidas. ACID reúne atomicidad, consistencia, aislamiento y durabilidad; su comportamiento concreto depende del motor y la configuración. El aislamiento determina cómo interactúan operaciones concurrentes. [Aislamiento en PostgreSQL](https://www.postgresql.org/docs/current/transaction-iso.html).

## 2. Capacidades y papel en una solución

Los modelos responden a distintas necesidades y no constituyen categorías siempre excluyentes.

| Modelo | Representación y función habitual |
|---|---|
| Relacional | Tablas, relaciones y restricciones; adecuado para información conectada y operaciones transaccionales. |
| Documental | Documentos con estructura anidada; permite agrupar datos consultados conjuntamente. |
| Clave-valor | Acceso mediante una clave; útil para búsquedas directas y determinados estados temporales. |
| Vectorial | Vectores y metadatos; recuperación por similitud. |

Un mismo sistema puede combinar capacidades. Incorporar varios gestores añade sincronización y operación; debe existir una necesidad concreta que lo justifique.

## 3. Criterios de elección y limitaciones

La elección debe comenzar por los datos y operaciones, no por la popularidad de un producto.

| Pregunta | Implicación |
|---|---|
| ¿Qué consultas y actualizaciones son frecuentes? | Orienta modelo e índices. |
| ¿Qué relaciones deben mantenerse válidas? | Determina restricciones y mecanismos de integridad. |
| ¿Cuánta concurrencia y crecimiento se esperan? | Condiciona despliegue, conexiones y capacidad. |
| ¿Qué pérdida de datos o interrupción resulta aceptable? | Define recuperación y copias. |
| ¿Hace falta un servidor compartido? | Permite comparar motores integrados y cliente-servidor. |

SQLite puede simplificar almacenamiento local; debe contrastarse su encaje con la concurrencia de escritura y el modo de acceso. [Criterios oficiales de SQLite](https://www.sqlite.org/whentouse.html).

La flexibilidad documental no elimina el diseño: MongoDB permite definir validaciones de estructura. [Modelado en MongoDB](https://www.mongodb.com/docs/manual/data-modeling/).

## 4. Estándares, convenciones y herramientas

Las referencias deben distinguir lenguaje, garantías y acuerdos propios:

- SQL para sistemas que lo implementen, con las particularidades de cada motor.
- Restricciones y transacciones documentadas por el gestor.
- Convenciones de nombres, unidades, identificadores y fechas.
- Migraciones o evolución de esquemas versionadas.
- Políticas de acceso, conservación y recuperación definidas por el proyecto.

No existe una guía de estilo única válida para todos los modelos de datos.

## 5. Buenas prácticas

Las siguientes recomendaciones del corpus reducen problemas de integridad y operación:

- Diseñar a partir de consultas, relaciones y reglas reales.
- Definir identificadores estables y restricciones verificables.
- Validar entradas y usar consultas parametrizadas donde corresponda.
- Añadir índices según mediciones; también consumen espacio y encarecen escrituras.
- Probar restauraciones, además de realizar copias.
- Aplicar permisos mínimos y separar credenciales de administración.
- Evitar duplicar datos sin definir su fuente y mecanismo de actualización.

Un **índice** es una estructura auxiliar para acelerar determinadas consultas; no mejora todas las operaciones.

## 6. Integración con otras tecnologías

Un **controlador** es una biblioteca que permite comunicarse con el gestor. Un **ORM** relaciona objetos del código y estructuras persistentes; no sustituye el diseño ni garantiza consultas eficientes.

La integración debe definir conexiones, transacciones, errores y formatos. Para conjuntos de entrenamiento o archivos grandes, debe evaluarse si conviene almacenar el contenido en archivos u objetos y conservar solo sus metadatos en la base de datos.

## 7. Decisiones para el documento técnico

Una **decisión técnica** de persistencia debe identificar datos, modelo, gestor, versión, acceso, restricciones, índices, recuperación y crecimiento previsto.

Si basta un archivo o almacenamiento local, no se debe imponer un servidor. Las comparaciones son síntesis del corpus; las garantías concretas deben verificarse en la documentación del producto seleccionado y dejarse pendientes cuando falten requisitos.
