# Express

| Campo | Información |
|---|---|
| Categoría | Framework web para Node.js |
| Ámbitos | APIs, servicios HTTP y aplicaciones web |
| Referencia | Documentación de Express; fijar versión y middleware compatibles |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Express es un framework de Node.js que organiza solicitudes HTTP mediante rutas y middleware**. Una ruta asocia una operación y una dirección con el código que la atiende.

Un **middleware** es una función que participa en el procesamiento de una solicitud: puede examinarla, modificar información, responder o transferir el control. El orden de ejecución afecta al comportamiento. Una operación que no responde ni continúa puede dejar la solicitud pendiente. [Guía de middleware](https://expressjs.com/en/guide/using-middleware.html).

Express proporciona una base deliberadamente limitada. Validación, persistencia, contratos y autenticación requieren seleccionar y configurar componentes adicionales.

## 2. Capacidades y papel en una solución

Express puede ofrecer una interfaz HTTP para operaciones de la aplicación.

| Necesidad | Función posible |
|---|---|
| API | Recibir datos, invocar operaciones y devolver resultados. |
| Interfaz web | Integrar plantillas o servir recursos cuando proceda. |
| Coordinación | Conectar clientes con servicios y almacenamiento. |
| Acceso a modelos | Exponer o intermediar funciones de inferencia o conversación. |

Una aplicación Express puede delegar cálculo en otros componentes. El framework no incorpora un motor de entrenamiento ni convierte operaciones intensivas en trabajo paralelo.

## 3. Criterios de elección y limitaciones

Las siguientes orientaciones son propuestas del corpus:

- Considerarlo si se necesita una API sobre Node.js y el equipo quiere elegir sus componentes.
- Valorar el coste de mantener una estructura y convenciones propias.
- Compararlo con frameworks más integrados cuando se necesiten muchas capacidades comunes.
- Evitar incorporarlo a tareas que no requieran acceso HTTP.

La flexibilidad facilita adaptaciones, pero también puede producir soluciones inconsistentes si cada ruta resuelve validación y errores de manera diferente. Su comportamiento ante errores asíncronos y patrones de rutas debe comprobarse para la versión elegida; no conviene mezclar ejemplos de ramas distintas.

## 4. Estándares, convenciones y herramientas

Las referencias deben concretar cómo se utiliza el framework:

- Semántica HTTP y contrato OpenAPI si se adopta.
- Convenciones JavaScript o TypeScript.
- Organización de rutas y orden de middleware.
- Reglas de análisis, formato y pruebas.
- Esquemas de entrada, salida y errores elegidos por el equipo.

No existe una estructura única obligatoria de carpetas para Express. La guía oficial de middleware define su mecanismo, no todas las decisiones de arquitectura de una aplicación.

## 5. Buenas prácticas

Estas recomendaciones combinan criterios del corpus y orientaciones de seguridad del framework:

- Definir un orden explícito para autenticación, validación, rutas y tratamiento de errores.
- Separar reglas de negocio de los objetos de solicitud y respuesta.
- Limitar cuerpos de solicitudes y validar datos antes de usarlos.
- No exponer trazas, credenciales ni detalles internos al cliente.
- Revisar cookies, transporte cifrado y dependencias según la exposición.
- Configurar correctamente la confianza en proxies antes de utilizar cabeceras reenviadas.
- Probar rutas desconocidas, accesos denegados y fallos de servicios externos.

La configuración de producción tiene requisitos diferentes de la de desarrollo. Debe contrastarse con las [buenas prácticas oficiales de seguridad](https://expressjs.com/en/advanced/best-practice-security.html).

## 6. Integración con otras tecnologías

Un **adaptador** conecta una operación de la aplicación con un servicio o mecanismo externo. Express puede integrar controladores de bases de datos, proveedores de identidad y servicios de otros lenguajes mediante adaptadores.

Se definirán tiempos de espera, reintentos y límites de conexiones. Los cálculos prolongados pueden bloquear la ejecución de otras solicitudes en Node.js; la necesidad de procesos separados debe evaluarse según carga y recuperación esperadas.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar el uso de Express y concretar Node.js, lenguaje, versión, middleware, contratos, permisos y persistencia.

Se documentarán también errores, pruebas, despliegue y mantenimiento de dependencias. Las fuentes oficiales describen el funcionamiento y medidas de seguridad; los criterios de elección son recomendaciones del corpus y deben ajustarse al producto.
