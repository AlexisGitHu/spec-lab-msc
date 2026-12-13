# SQL

| Campo | Información |
|---|---|
| Categoría | Lenguaje de definición y consulta de datos |
| Ámbitos | Persistencia relacional, análisis y transformación |
| Referencia | SQL y dialecto del gestor; verificar versión y controlador |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**SQL es un lenguaje utilizado para definir estructuras, consultar y modificar datos en sistemas de bases de datos**. Su enfoque es principalmente declarativo: se expresa el resultado buscado y el gestor determina cómo obtenerlo.

Una **consulta** solicita información según condiciones. Una **combinación o JOIN** relaciona filas de tablas mediante criterios. Una **agregación** resume conjuntos de filas, por ejemplo mediante recuentos. [Introducción a SQL](https://www.postgresql.org/docs/current/tutorial-sql.html) y [combinaciones de tablas](https://www.postgresql.org/docs/current/tutorial-join.html).

Los gestores implementan dialectos y extensiones. Conocer SQL no significa que cualquier sentencia sea portable sin cambios entre PostgreSQL, SQLite, MySQL u otros motores.

## 2. Capacidades y papel en una solución

SQL permite trabajar cerca del almacenamiento cuando la operación puede expresarse mediante consultas.

| Necesidad | Función posible |
|---|---|
| Estructura | Definir tablas y restricciones. |
| Consulta | Seleccionar, filtrar, combinar y ordenar información. |
| Modificación | Insertar, actualizar y eliminar datos. |
| Análisis | Resumir datos y preparar conjuntos de trabajo. |

SQL puede participar en servicios, informes o preparación de datos para modelos. No sustituye todos los procesos de aplicación ni implica que sea necesario copiar toda la información a memoria para analizarla.

## 3. Criterios de elección y limitaciones

Estas recomendaciones del corpus orientan su utilización:

- Preferir consultas cuando filtrado, combinación o agregación puedan resolverse eficientemente en el motor.
- Comparar SQL directo y ORM según complejidad, control y mantenibilidad.
- Revisar compatibilidad cuando se prevea cambiar de gestor.
- Medir las consultas críticas con volúmenes representativos.

Un **índice** es una estructura auxiliar que puede acelerar determinadas búsquedas a costa de espacio y mantenimiento. El resultado de una consulta no tiene un orden garantizado sin una ordenación explícita. [Orden de resultados](https://www.postgresql.org/docs/current/queries-order.html).

`NULL` representa ausencia o desconocimiento de un valor. No debe tratarse como una cadena vacía o como cero; las condiciones deben contemplar su semántica.

## 4. Estándares, convenciones y herramientas

Las referencias deben indicar qué parte es portable y cuál depende del producto:

- Estándar SQL y documentación del dialecto elegido.
- Convenciones de nombres, alias, formato y unidades.
- Parámetros de consultas gestionados por el controlador.
- Restricciones y transacciones del motor.
- Herramientas de análisis de planes y migraciones seleccionadas.

No existe un estilo universal obligatorio para mayúsculas o distribución de sentencias. Las convenciones del proyecto deben mejorar legibilidad y revisión sin confundirse con requisitos sintácticos.

## 5. Buenas prácticas

Estas recomendaciones buscan preservar seguridad, integridad y rendimiento:

- Separar instrucciones y valores mediante parámetros.
- Limitar identificadores dinámicos a opciones permitidas, en lugar de aceptar texto arbitrario.
- Solicitar solo datos necesarios y definir límites cuando corresponda.
- Revisar multiplicación de filas y duplicados en combinaciones.
- Agrupar modificaciones relacionadas en transacciones apropiadas.
- Comprobar filtros antes de operaciones que modifican grandes conjuntos.
- Revisar planes y pruebas antes de añadir índices o reescribir consultas.

La **inyección SQL** ocurre cuando una entrada altera la estructura prevista de una consulta. Parametrizar valores es una defensa fundamental; no convierte automáticamente cualquier construcción dinámica en segura. [Prevención de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html).

## 6. Integración con otras tecnologías

Un **controlador** conecta el lenguaje de la aplicación con el motor y transmite consultas y parámetros. Debe definir conexiones, transacciones, errores y correspondencia de tipos.

Un ORM puede generar SQL, pero sus consultas deben poder analizarse. El diseño debe considerar importes, fechas, valores ausentes y precisión numérica. Las operaciones concurrentes requieren comprender el aislamiento del gestor para no asumir una coherencia que no ofrece la configuración elegida.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe concretar motor, dialecto, estrategia de acceso, convenciones, consultas críticas, índices y límites transaccionales.

También se documentarán permisos, validación, migraciones y pruebas. Las fuentes oficiales muestran mecanismos concretos; los criterios de diseño son recomendaciones del corpus y deben comprobarse con datos y carga representativos.
