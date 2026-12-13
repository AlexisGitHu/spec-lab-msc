# HTTP y diseño de APIs REST

| Campo | Información |
|---|---|
| Categoría | APIs y comunicación |
| Ámbitos | Servicios, aplicaciones e integración de procesos |
| Referencia | HTTP: RFC 9110; PATCH: RFC 5789; errores: RFC 9457 |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**HTTP es un protocolo de comunicación basado en solicitudes y respuestas**. Una **API HTTP** permite a otros componentes utilizar operaciones a través de ese protocolo. Un **endpoint** combina una dirección de acceso con una operación admitida.

**REST es un estilo arquitectónico para sistemas distribuidos**, con restricciones como separación cliente-servidor, interacción sin estado de sesión en el servidor, caché e interfaz uniforme. No toda API que devuelve JSON cumple todas las restricciones REST. [Definición de Fielding](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm).

Un **recurso** es una entidad identificable; su representación son los datos intercambiados sobre ella. Una petición sin estado debe aportar la información necesaria para procesarla, sin depender de una conversación de sesión almacenada por el servidor.

## 2. Capacidades y papel en una solución

Una API permite conectar interfaces, automatizaciones, servicios de datos y modelos sin que compartan lenguaje de programación.

| Método | Semántica general |
|---|---|
| GET | Solicitar una representación sin pedir modificar el recurso. |
| POST | Solicitar un procesamiento definido por el recurso. |
| PUT | Crear o reemplazar el estado del recurso identificado. |
| PATCH | Aplicar modificaciones parciales según un formato definido. |
| DELETE | Solicitar retirar la asociación del recurso con su dirección. |

La **idempotencia** significa que repetir una operación tiene el mismo efecto previsto que realizarla una vez. No exige respuestas idénticas. PUT y DELETE son idempotentes por definición; POST y PATCH no lo son necesariamente. [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) y [RFC 5789](https://www.rfc-editor.org/rfc/rfc5789.html).

## 3. Criterios de elección y limitaciones

Los siguientes criterios son recomendaciones del corpus:

- Utilizar una API cuando componentes separados necesiten un contrato de acceso.
- Valorar HTTP para interacciones de petición y respuesta con herramientas ampliamente compatibles.
- Comparar otros mecanismos si se requiere comunicación continua, eventos o transferencia especializada.
- Evitar una separación por red cuando una llamada local sea suficiente.

Un trabajo largo puede representarse como un recurso cuyo estado se consulta. No debe mantenerse una solicitud abierta indefinidamente sin analizar tiempos de espera y recuperación.

## 4. Estándares y convenciones

Las referencias tienen distinto alcance: las normas del protocolo deben respetarse; los acuerdos de diseño se documentan como decisiones.

- Semántica HTTP: RFC 9110.
- Actualizaciones parciales: RFC 5789.
- Errores estructurados: [Problem Details, RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html).
- Descripción del contrato: [OpenAPI](https://spec.openapis.org/oas/latest.html).
- Convenciones de rutas, paginación, filtros y evolución: propias del proyecto.

OpenAPI es un formato para describir operaciones y esquemas. No garantiza por sí solo validación, seguridad ni cumplimiento completo de REST.

## 5. Buenas prácticas

Estas recomendaciones permiten que los clientes comprendan y utilicen el contrato:

- Nombrar recursos de forma consistente y documentar operaciones no evidentes.
- Validar entradas y limitar tamaño, frecuencia y coste de solicitudes.
- Distinguir errores del cliente y del servidor con respuestas coherentes.
- Documentar paginación, ordenación y comportamiento ante listas vacías.
- Diseñar reintentos para evitar efectos duplicados en operaciones sensibles.
- Planificar compatibilidad cuando cambien campos u operaciones.
- Evitar revelar trazas internas o secretos en mensajes de error.

Problem Details permite comunicar errores legibles por máquinas sin inventar un formato completamente nuevo. Su uso debe ajustarse a las necesidades del contrato. [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html).

## 6. Integración y seguridad

La **autorización** determina si un solicitante puede realizar una operación sobre un recurso. Debe comprobarse en el servicio, aunque el cliente o la interfaz hayan validado permisos.

La integración debe definir cifrado de transporte, autenticación, errores y límites. CORS es un mecanismo del navegador para controlar determinados accesos entre orígenes; no sustituye la autorización. [Seguridad de APIs, OWASP](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe identificar consumidores, recursos, métodos, esquemas, errores, permisos y compatibilidad.

Se concretarán también límites, reintentos, documentación y pruebas de contrato. REST es una opción arquitectónica: no debe exigirse a componentes que no necesitan una API. Los criterios de selección son recomendaciones del corpus apoyadas en los estándares enlazados.
