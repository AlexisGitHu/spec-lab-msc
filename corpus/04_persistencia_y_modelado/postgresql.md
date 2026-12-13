# PostgreSQL

| Campo | Información |
|---|---|
| Categoría | Gestor de bases de datos relacional |
| Ámbitos | Persistencia, transacciones, consultas e integración de datos |
| Referencia | Documentación oficial; confirmar versión y extensiones |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**PostgreSQL es un sistema gestor de bases de datos objeto-relacional de código abierto**. Utiliza SQL y permite definir tablas, relaciones, restricciones y operaciones transaccionales.

Una **restricción de integridad** es una regla que la base de datos comprueba al modificar información. Las claves primarias identifican registros; las claves foráneas mantienen referencias válidas entre tablas. PostgreSQL también dispone de tipos y mecanismos de extensión que amplían sus capacidades. [Descripción oficial](https://www.postgresql.org/docs/current/intro-whatis.html) y [restricciones](https://www.postgresql.org/docs/current/ddl-constraints.html).

Una **transacción** agrupa operaciones con garantías de ejecución. El nivel de aislamiento define qué interferencias entre operaciones concurrentes se permiten. Debe elegirse y comprenderse, no suponerse que todas las transacciones equivalen a una ejecución secuencial. [Aislamiento](https://www.postgresql.org/docs/current/transaction-iso.html).

## 2. Capacidades y papel en una solución

PostgreSQL puede mantener la información de referencia de distintos tipos de sistemas.

| Necesidad | Función posible |
|---|---|
| Datos relacionados | Entidades, relaciones y restricciones verificables. |
| Operaciones coordinadas | Cambios agrupados mediante transacciones. |
| Consulta y análisis | Filtrado, agregaciones y combinación de tablas. |
| Procesos de datos o IA | Metadatos, ejecuciones, resultados y trazabilidad. |

El almacenamiento vectorial puede añadirse mediante extensiones como pgvector. Esa funcionalidad debe declararse como extensión, comprobarse en el despliegue y evaluarse por separado. [Repositorio oficial de pgvector](https://github.com/pgvector/pgvector).

## 3. Criterios de elección y limitaciones

Estos criterios son recomendaciones del corpus:

- Considerarlo cuando las relaciones, consultas y reglas de integridad sean importantes.
- Valorar su uso si varias operaciones deben mantenerse coherentes dentro de una transacción.
- Comparar con almacenamiento integrado cuando no se necesite un servidor compartido.
- Evitar seleccionarlo solo porque el producto vaya a incorporar IA: la necesidad de persistencia debe estar definida.

El rendimiento depende del diseño, consultas, índices y recursos. Un servidor añade administración, conexiones y copias de seguridad. El crecimiento no se resuelve automáticamente añadiendo réplicas; las escrituras, la consistencia y las consultas necesitan un diseño específico.

## 4. Estándares, convenciones y herramientas

Las referencias combinan capacidades del motor y acuerdos propios:

- SQL y particularidades de PostgreSQL.
- Restricciones e aislamiento documentados por la versión elegida.
- Convenciones de tablas, columnas, claves y unidades.
- Migraciones versionadas.
- Herramientas de consulta, análisis de planes y copias seleccionadas.

No existe una única guía obligatoria de nombres para todas las aplicaciones PostgreSQL. Las extensiones y controladores deben ser compatibles con el servidor.

## 5. Buenas prácticas

Las siguientes recomendaciones buscan proteger datos y controlar el rendimiento:

- Definir claves y restricciones además de validaciones en la aplicación.
- Utilizar parámetros en consultas y permisos mínimos para cada función.
- Mantener transacciones breves y establecer una política para conflictos y reintentos.
- Crear índices según consultas reales y revisar su coste de mantenimiento.
- Controlar el número de conexiones y detectar consultas lentas.
- Revisar migraciones y comprobar restauraciones en un entorno adecuado.

Una **copia de seguridad** es una copia recuperable de los datos. Una réplica operativa no sustituye automáticamente una estrategia de recuperación frente a borrados o corrupción lógica. [Opciones de copia y restauración](https://www.postgresql.org/docs/current/backup.html).

## 6. Integración con otras tecnologías

Un **controlador** conecta la aplicación con PostgreSQL. Un ORM puede facilitar operaciones, pero no elimina la necesidad de comprender consultas y transacciones.

Se definirán conexiones, credenciales, tipos, zonas horarias y comportamiento ante fallos. Para grandes archivos o artefactos de modelos, debe evaluarse almacenar el contenido fuera del gestor y conservar referencias y metadatos. Esta es una decisión de diseño, no una prohibición del motor.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe concretar modelo, versión, extensiones, controlador, restricciones, transacciones, índices, copias y mantenimiento.

También se documentarán volumen, concurrencia, recuperación esperada y pruebas de integridad. Las funcionalidades proceden de las referencias oficiales; las preferencias de arquitectura y operación son criterios del corpus que deben contrastarse con los requisitos.
