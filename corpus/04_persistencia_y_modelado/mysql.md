# MySQL

| Campo | Valor |
|---|---|
| Categoría | Persistencia y modelado |
| Ámbitos | Aplicaciones transaccionales, servicios, gestión de información |
| Referencia | MySQL; manual de la rama 8.4 para las capacidades citadas |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

MySQL es un sistema gestor de bases de datos relacionales que organiza información en tablas y permite consultarla mediante SQL. Funciona como un servicio al que se conectan aplicaciones y herramientas. Su arquitectura admite motores de almacenamiento, componentes que determinan cómo se guardan y gestionan los datos.

InnoDB es un motor transaccional de MySQL que ofrece claves foráneas, bloqueo por filas y recuperación tras fallos. Las garantías de una operación dependen del motor, el aislamiento y la configuración de durabilidad; no deben extrapolarse a cualquier tabla. Véase la [introducción oficial a InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-introduction.html).

## 2. Capacidades y papel en una solución

MySQL puede actuar como fuente principal de datos estructurados y compartidos. Es aplicable a registros de usuarios, inventarios, experimentos, ejecuciones de procesos, permisos y metadatos de modelos. Las transacciones agrupan cambios que deben confirmarse o cancelarse conjuntamente.

Su papel habitual es conservar información e imponer restricciones de integridad. Los archivos voluminosos y artefactos de entrenamiento pueden almacenarse fuera de la base de datos, manteniendo en ella sus identificadores y metadatos. Esta separación requiere coordinar borrados y actualizaciones.

## 3. Criterios de elección y limitaciones

Conviene considerarlo cuando existen relaciones claras, consultas estructuradas y experiencia operativa con su ecosistema. La elección frente a PostgreSQL, MariaDB o SQLite debe responder a requisitos concretos, disponibilidad de servicios y compatibilidad de herramientas.

No evita diseñar índices ni analizar consultas. Un esquema deficiente o una transacción prolongada puede provocar bloqueos y latencia. La replicación introduce decisiones sobre disponibilidad y retraso de lectura; añadir réplicas no elimina todos los límites de escritura. Para cargas analíticas extensas puede resultar conveniente un sistema especializado.

## 4. Estándares, convenciones y herramientas

El proyecto debe concretar las convenciones que utilizará; no existe una única guía de estilo obligatoria para todos los esquemas MySQL. Las referencias principales son:

- SQL y particularidades del dialecto MySQL.
- Convención consistente de nombres de tablas, columnas y restricciones.
- Migraciones versionadas y revisión de cambios de esquema.
- Consultas parametrizadas y cuentas con privilegios mínimos.
- Codificación, intercalación y modos SQL explícitos.

Los modos SQL influyen en la validación y el comportamiento de las sentencias. Deben mantenerse coherentes entre entornos y comprobarse en las actualizaciones, según el [manual de modos SQL](https://dev.mysql.com/doc/refman/8.4/en/sql-mode.html).

## 5. Buenas prácticas

El diseño debe expresar las reglas mediante tipos adecuados, claves, unicidad y restricciones compatibles con la versión elegida. Se deben evitar transacciones innecesariamente largas y comprobar los planes de ejecución de las consultas relevantes con datos representativos.

Las copias deben responder a objetivos de recuperación y probarse mediante restauraciones. Una réplica puede reproducir borrados accidentales y no sustituye una copia independiente. La elección entre copias lógicas, físicas y recuperación basada en registros depende del entorno; véase [copia y recuperación](https://dev.mysql.com/doc/refman/8.4/en/backup-and-recovery.html).

## 6. Integración con otras tecnologías

MySQL se integra con Python y Node.js mediante controladores y bibliotecas de acceso a datos. Un ORM traduce operaciones de objetos a consultas, pero no elimina las diferencias del motor ni garantiza consultas eficientes. Deben verificarse el controlador, las migraciones y el conjunto de conexiones utilizado por cada servicio.

## 7. Decisiones para el documento técnico

La propuesta debe justificar por qué MySQL satisface las relaciones, transacciones y consultas previstas. Debe identificar versión, motor, esquema, índices principales, aislamiento, gestión de conexiones, seguridad y recuperación. Las necesidades de replicación o escalado se justificarán con carga y disponibilidad esperadas, sin asumirlas como requisitos universales.
