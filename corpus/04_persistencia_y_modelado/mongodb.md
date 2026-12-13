# MongoDB

| Campo | Información |
|---|---|
| Categoría | Gestor de bases de datos documental |
| Ámbitos | Información estructurada en documentos y servicios de datos |
| Referencia | Manual oficial; verificar versión, modalidad y controlador |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**MongoDB es un sistema gestor de bases de datos que almacena información en documentos BSON**, una representación binaria con tipos de datos. Una colección agrupa documentos, que pueden contener campos anidados y listas.

El **esquema flexible** permite que los documentos no tengan exactamente los mismos campos. Esto no significa ausencia de diseño: el modelo debe responder a las consultas y reglas del sistema. MongoDB permite incorporar validación de estructura y valores. [Modelado](https://www.mongodb.com/docs/manual/data-modeling/) y [validación](https://www.mongodb.com/docs/manual/core/schema-validation/).

Una **operación atómica** se aplica como una unidad. Las escrituras sobre un documento son atómicas; existen transacciones para varios documentos en despliegues compatibles, con costes y condiciones adicionales. [Transacciones](https://www.mongodb.com/docs/manual/core/transactions/).

## 2. Capacidades y papel en una solución

MongoDB puede representar conjuntos de datos que la aplicación suele consultar y modificar como una unidad.

| Necesidad | Función posible |
|---|---|
| Estructuras anidadas | Conservar información relacionada dentro de un documento. |
| Variantes de información | Representar tipos relacionados con campos diferentes. |
| Procesamiento y consulta | Filtrar, indexar y agregar documentos. |
| Sistemas con IA | Guardar configuraciones, conversaciones o metadatos cuando el modelo documental encaje. |

No debe elegirse por el mero hecho de trabajar con JSON o IA. Los datos pueden tener relaciones o reglas que hagan preferible otro modelo.

## 3. Criterios de elección y limitaciones

La decisión principal consiste en determinar qué datos se leen y actualizan juntos.

- Considerarlo cuando la estructura documental refleje las operaciones habituales.
- Valorar la flexibilidad si existen variantes conocidas y reglas de validación explícitas.
- Comparar con un motor relacional si predominan relaciones complejas y restricciones entre entidades.
- Evitar documentos que crezcan indefinidamente o dupliquen información sin estrategia de actualización.

La **incrustación** guarda datos relacionados dentro del documento; la **referencia** mantiene un identificador hacia otro documento. Ambas tienen costes y condiciones. El esquema flexible no elimina las migraciones lógicas cuando cambia el significado de los datos. [Guía de modelado](https://www.mongodb.com/docs/manual/data-modeling/).

## 4. Estándares, convenciones y herramientas

Las referencias deben concretarse según el despliegue:

- BSON y tipos admitidos por el motor.
- Validadores de esquema soportados por MongoDB.
- Convenciones de colecciones, campos e identificadores.
- Controlador oficial compatible con el lenguaje.
- Versionado y evolución de documentos.

La validación basada en JSON Schema tiene particularidades de MongoDB; no debe suponerse compatibilidad completa con cualquier versión o herramienta externa. [Referencia de validación](https://www.mongodb.com/docs/manual/core/schema-validation/).

## 5. Buenas prácticas

Las siguientes recomendaciones del corpus buscan mantener coherencia y costes controlados:

- Diseñar documentos desde las consultas y actualizaciones previstas.
- Validar campos relevantes incluso cuando otros sean opcionales.
- Elegir incrustación o referencias según tamaño, frecuencia de cambio y acceso.
- Crear índices para consultas reales y revisar el coste de escritura.
- Evitar listas sin límite y duplicaciones sin responsable de sincronización.
- Revisar los filtros construidos desde entradas externas para impedir cambios no autorizados en la consulta.
- Probar copias, recuperación y permisos del despliegue seleccionado.

Las transacciones no deben utilizarse como sustituto de un modelo bien delimitado. Su alcance y coste se documentan en la [referencia oficial](https://www.mongodb.com/docs/manual/core/transactions/).

## 6. Integración con otras tecnologías

La **integración** establece cómo la aplicación intercambia documentos con el gestor. Debe preservar los tipos BSON y definir su representación externa cuando se utilice JSON.

Se concretarán conexiones, errores, escrituras y consistencia de lectura. Las capacidades de búsqueda, operación y seguridad pueden variar entre modalidades; no deben atribuirse todas las funciones de un servicio gestionado a cualquier instalación.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar el modelo documental e identificar colecciones, validadores, relaciones, índices, transacciones y evolución de datos.

También se especificarán versión, modalidad, controlador, recuperación y requisitos operativos. Las recomendaciones comparativas son síntesis del corpus; las garantías concretas deben comprobarse en las fuentes oficiales para el despliegue elegido.
