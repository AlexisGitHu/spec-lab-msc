# SQLite

| Campo | Información |
|---|---|
| Categoría | Motor de base de datos SQL integrado |
| Ámbitos | Aplicaciones locales, herramientas y persistencia con operación sencilla |
| Referencia | Documentación oficial; comprobar biblioteca y opciones de conexión |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**SQLite es un motor de base de datos SQL que se integra en el proceso de una aplicación y puede almacenar la información en un archivo local**. No necesita un servidor de base de datos independiente para su uso habitual.

Permite tablas, consultas, índices y transacciones. Su arquitectura resuelve necesidades diferentes de las de un gestor cliente-servidor. No debe considerarse únicamente una base de datos de prueba, ni suponerse adecuada para cualquier carga. [Usos apropiados de SQLite](https://www.sqlite.org/whentouse.html).

El **dialecto SQL** es el conjunto de construcciones admitidas por el motor. SQLite implementa gran parte de SQL y mantiene particularidades que deben verificarse al migrar desde otro sistema. [Lenguaje de SQLite](https://www.sqlite.org/lang.html).

## 2. Capacidades y papel en una solución

SQLite puede proporcionar persistencia sin añadir un servicio separado.

| Necesidad | Función posible |
|---|---|
| Aplicación local | Datos y configuración consultables mediante SQL. |
| Herramienta de análisis | Preparación y consulta de información estructurada. |
| Prototipo | Validar operaciones con un entorno reducido. |
| Proceso de datos o IA | Metadatos, ejecuciones y resultados de alcance controlado. |

También puede utilizarse detrás de un servicio cuando sus requisitos encajen. Lo relevante es el patrón de acceso y escritura, no la etiqueta «web» o «local» por sí sola.

## 3. Criterios de elección y limitaciones

Los siguientes criterios combinan la guía oficial con recomendaciones del corpus:

- Considerarlo cuando los datos sean accesibles desde la aplicación y no se necesite un servidor compartido.
- Valorar la sencillez de distribución, operación y recuperación.
- Comparar con gestores cliente-servidor si muchos procesos necesitan escribir simultáneamente.
- Evitar acceso directo al mismo archivo desde múltiples máquinas mediante sistemas de archivos de red sin analizar sus garantías.

SQLite permite lectores concurrentes, pero serializa las escrituras sobre una base de datos. Los modos de registro pueden mejorar la coexistencia de lectores y escritor sin convertirlo en un motor de múltiples escritores simultáneos. [Criterios de concurrencia](https://www.sqlite.org/whentouse.html).

## 4. Estándares, convenciones y herramientas

Las referencias deben recoger las particularidades del motor:

- Dialecto SQL de SQLite.
- Convenciones de nombres y migraciones del proyecto.
- Política de tipos y uso de tablas STRICT si corresponde.
- Activación y comprobación de claves foráneas.
- Controlador, configuración y herramientas de copia seleccionados.

Las **tablas STRICT** aplican reglas de tipos más restrictivas que el modo habitual. [Tablas estrictas](https://www.sqlite.org/stricttables.html). Las claves foráneas deben comprobarse y habilitarse por conexión según la configuración; no debe confiarse en que estén activas por defecto. [Claves foráneas](https://www.sqlite.org/foreignkeys.html).

## 5. Buenas prácticas

Estas recomendaciones favorecen integridad y recuperación:

- Mantener transacciones breves y gestionar esperas o conflictos de escritura.
- Utilizar consultas parametrizadas y restricciones verificables.
- Registrar migraciones y comprobar diferencias con otros motores.
- Proteger el archivo mediante permisos del sistema operativo.
- Utilizar un procedimiento de copia coherente con la actividad de la base de datos.
- Probar restauraciones y no asumir que copiar solo un archivo durante escrituras es suficiente.

La **copia consistente** representa un estado recuperable de los datos. SQLite proporciona mecanismos de copia en línea; deben seleccionarse según la aplicación y su controlador. [API de copias](https://www.sqlite.org/backup.html).

## 6. Integración con otras tecnologías

Un **controlador** permite utilizar SQLite desde el lenguaje de la aplicación. Un ORM puede facilitar consultas, pero debe respetar capacidades y restricciones del motor.

Las pruebas realizadas con SQLite no demuestran automáticamente que funcionen migraciones, concurrencia o tipos de otro gestor de producción. Si se usan motores distintos, se requieren comprobaciones representativas en ambos entornos.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar ubicación, versión, acceso, concurrencia, tipos, claves foráneas, migraciones y copias.

Se documentarán los límites que motivarían cambiar de motor y cómo se conservarían los datos. Las referencias oficiales fundamentan capacidades; la selección debe basarse en carga y operación previstas, no únicamente en su facilidad inicial.
