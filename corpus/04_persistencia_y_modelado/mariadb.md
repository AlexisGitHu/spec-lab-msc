# MariaDB

| Campo | Valor |
|---|---|
| Categoría | Persistencia y modelado |
| Ámbitos | Aplicaciones transaccionales, servicios y sistemas de información |
| Referencia | MariaDB Server; capacidades sujetas a versión y motor |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

MariaDB es un sistema gestor de bases de datos relacionales surgido a partir de MySQL y desarrollado como un producto independiente. Utiliza SQL y admite diferentes motores de almacenamiento. Su origen común facilita determinadas integraciones, pero no implica equivalencia completa entre ambos productos ni entre todas sus versiones.

La compatibilidad debe comprobarse para consultas, tipos, autenticación, controladores, replicación y herramientas operativas. La documentación mantiene una [comparación de compatibilidad entre MariaDB y MySQL](https://mariadb.com/docs/release-notes/community-server/about/compatibility-and-differences/mariadb-vs-mysql-compatibility).

## 2. Capacidades y papel en una solución

MariaDB puede conservar datos estructurados, relaciones y estados de procesos: registros administrativos, catálogos, metadatos científicos, historial de ejecuciones o información de aplicaciones. Permite centralizar el acceso desde varios servicios y aplicar restricciones dentro de la base de datos.

InnoDB es un motor de almacenamiento con transacciones, bloqueo por filas y recuperación tras fallos. Es una opción para operaciones que requieren cambios coordinados y claves foráneas. Estas propiedades deben evaluarse por motor y configuración, como recoge la [introducción a InnoDB](https://mariadb.com/docs/server/server-usage/storage-engines/innodb/innodb-storage-engine-introduction).

## 3. Criterios de elección y limitaciones

Resulta pertinente cuando se necesita un servidor relacional y existen conocimientos, infraestructura o herramientas compatibles con MariaDB. Su selección debe considerar mantenimiento, soporte de la versión, disponibilidad de alojamiento y necesidades funcionales.

Una migración desde MySQL exige pruebas con el esquema y las consultas reales. Las diferencias no se resuelven únicamente cambiando la cadena de conexión. Tampoco debe elegirse un motor especializado sin comprobar sus restricciones transaccionales y operativas.

El rendimiento depende del modelo, los índices, la concurrencia y el hardware. La distribución y la replicación añaden complejidad; no sustituyen el análisis de consultas ni garantizan escalabilidad ilimitada.

## 4. Estándares, convenciones y herramientas

Las convenciones deben quedar documentadas para el equipo. Son referencias relevantes:

- SQL y extensiones propias de MariaDB.
- Nomenclatura consistente de tablas, columnas, claves e índices.
- Migraciones de esquema versionadas.
- Consultas parametrizadas y separación de cuentas por responsabilidad.
- Configuración explícita de codificación, intercalación y modos SQL.

No existe una guía de nombres universal obligatoria. El motor, el controlador y la versión elegidos forman parte del contrato técnico de la aplicación.

## 5. Buenas prácticas

Las reglas persistentes deben expresarse mediante restricciones cuando el motor las admita. Las transacciones deben tener un alcance limitado y gestionar los errores de concurrencia. Se revisarán consultas frecuentes, planes de ejecución y crecimiento de índices antes de introducir infraestructura adicional.

Las copias requieren una herramienta compatible y un procedimiento de restauración verificado. MariaDB Backup permite copias físicas; la preparación y restauración siguen condiciones específicas del producto. Véase la [descripción de mariadb-backup](https://mariadb.com/docs/server/server-usage/backup-and-restore/mariadb-backup/mariadb-backup-overview). La réplica y la copia de seguridad cumplen funciones diferentes.

## 6. Integración con otras tecnologías

MariaDB puede utilizarse desde aplicaciones Python y JavaScript mediante controladores y ORM compatibles. La compatibilidad declarada debe contrastarse con las versiones concretas del servidor y las bibliotecas. Las migraciones generadas por un ORM requieren revisión, especialmente al cambiar de MySQL a MariaDB o a otro gestor.

## 7. Decisiones para el documento técnico

La propuesta debe explicar la elección frente a MySQL, PostgreSQL o SQLite, e identificar versión, motor, esquema, consultas principales y requisitos transaccionales. También debe concretar alojamiento, privilegios, conexiones, actualización y recuperación. Si existe una migración, incluirá validación de compatibilidad, reconciliación de datos y una estrategia de retorno viable.
