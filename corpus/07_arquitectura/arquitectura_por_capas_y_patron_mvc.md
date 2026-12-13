# Arquitectura por capas y patrón MVC

| Campo | Información |
|---|---|
| Categoría | Arquitectura y organización del software |
| Ámbitos | Aplicaciones, servicios y procesos con varias responsabilidades |
| Referencia | Principios de separación; terminología adaptable al framework |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

La **arquitectura por capas es una organización del software que agrupa responsabilidades y define qué dependencias se permiten entre ellas**. Una capa es una separación lógica; un nivel de despliegue es una separación física. Varias capas pueden ejecutarse dentro de un único proceso. [Arquitectura N-tier de Microsoft](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier).

El **patrón MVC, modelo-vista-controlador, separa información y comportamiento del dominio, presentación e interpretación de interacciones**. El modelo no equivale únicamente a la base de datos: representa también estado y operaciones relevantes. Las implementaciones concretas varían. [Descripción de MVC](https://learn.microsoft.com/en-us/aspnet/core/mvc/overview).

Capas y MVC no son sinónimos ni alternativas excluyentes. Pueden combinarse si sus responsabilidades quedan claras.

## 2. Capacidades y papel en una solución

La separación ayuda a modificar y comprobar una responsabilidad sin depender de todos los detalles del sistema.

| Responsabilidad | Función posible |
|---|---|
| Entrada o presentación | Recibir solicitudes, comandos o interacciones. |
| Aplicación | Coordinar operaciones y sus resultados. |
| Dominio | Expresar reglas y conceptos propios del problema. |
| Infraestructura | Acceder a archivos, bases de datos o servicios. |

Esta tabla es una propuesta de organización, no una estructura obligatoria. Un proceso de entrenamiento puede separar coordinación, transformación de datos y acceso a recursos sin necesitar vistas. MVC resulta pertinente cuando existen interacciones y presentación que conviene distinguir.

## 3. Criterios de elección y limitaciones

Los criterios siguientes son recomendaciones del corpus:

- Adoptar separaciones cuando reduzcan dependencias y faciliten pruebas o cambios previsibles.
- Mantener una organización más sencilla en scripts pequeños con una responsabilidad clara.
- Evitar crear capas que solo reenvían llamadas sin aportar una frontera útil.
- No convertir cada capa en un servicio por defecto; la separación de despliegue introduce comunicación y fallos adicionales.

Un **monolito modular** es una aplicación desplegada como una unidad y organizada en módulos con responsabilidades definidas. Puede utilizar capas o MVC. La modularidad no exige microservicios ni garantiza por sí sola independencia entre componentes.

## 4. Convenciones y referencias

Un **contrato entre componentes** define operaciones y datos que una parte ofrece a otra. Para documentar la arquitectura conviene declarar:

- Responsabilidades de cada módulo o capa.
- Dependencias permitidas y prohibidas.
- Contratos de entrada, salida y errores.
- Ubicación de reglas y límites transaccionales.
- Terminología y convenciones del framework utilizado.

No existe una norma universal que imponga tres capas, determinados nombres de carpetas o una ubicación idéntica de todas las reglas. Las referencias de Microsoft ilustran principios, no obligan a utilizar su plataforma.

## 5. Buenas prácticas

Estas recomendaciones convierten la separación conceptual en comportamiento verificable:

- Mantener reglas importantes fuera de controles de interfaz y dependencias de transporte.
- Evitar ciclos de dependencias que hagan inseparables los módulos.
- Centralizar cada regla sin crear un componente general que concentre todo.
- Mantener explícitas las operaciones que modifican datos o producen efectos externos.
- Probar reglas con datos controlados y comprobar integraciones por separado.
- Revisar si cada abstracción facilita un cambio o una comprobación concreta.

Un **efecto externo** es una modificación observable fuera de una función, como escribir datos o enviar una solicitud. Identificarlo ayuda a controlar errores y pruebas.

## 6. Integración con otras tecnologías

La arquitectura establece dónde se sitúan frameworks, almacenamiento y modelos. Un framework debe ocupar responsabilidades concretas, sin definir automáticamente todas las fronteras.

La comunicación puede realizarse mediante llamadas locales o contratos de red. La dirección de llamadas y la dirección de dependencias del código deben documentarse; no siempre coinciden cuando se utilizan interfaces. Separar carpetas sin controlar importaciones no asegura una arquitectura por capas.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe describir componentes, responsabilidades, dependencias y despliegue. También debe explicar qué significa MVC en el framework elegido y qué capas resultan necesarias.

Se definirán reglas comprobables, por ejemplo qué módulos pueden acceder al almacenamiento, y pruebas para verificar los límites. Las propuestas de organización son síntesis del corpus y deben justificarse por la complejidad del sistema, no por preferencia terminológica.
