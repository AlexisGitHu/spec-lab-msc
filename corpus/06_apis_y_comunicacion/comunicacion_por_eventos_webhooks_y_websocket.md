# Comunicación por eventos, webhooks y WebSocket

| Campo | Valor |
|---|---|
| Categoría | APIs y comunicación |
| Ámbitos | Integraciones, notificaciones, trabajos asíncronos e interacción |
| Referencia | Eventos de aplicación, entregas HTTP y protocolo WebSocket |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

Un evento es una representación de un hecho ocurrido en un sistema, como la finalización de un proceso. La comunicación por eventos permite que otros componentes reaccionen a ese hecho. Un comando, en cambio, solicita ejecutar una acción y puede ser rechazado.

Un webhook es una notificación que un emisor envía mediante una petición HTTP a una dirección acordada. WebSocket es un protocolo que permite comunicación bidireccional sobre una conexión persistente. Son mecanismos diferentes: un evento puede transportarse por cualquiera de ellos o mediante mensajería. El protocolo se define en [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html).

## 2. Capacidades y papel en una solución

Estos mecanismos permiten desacoplar interacciones y comunicar cambios sin exigir consultas constantes al servicio original. Su elección depende del flujo y de las garantías necesarias.

| Necesidad | Alternativa que considerar |
|---|---|
| Recibir cambios de un servicio externo | Webhook |
| Intercambio interactivo en ambas direcciones | WebSocket |
| Procesamiento diferido con recuperación de mensajes | Cola o registro de eventos persistente |
| Comprobar ocasionalmente el estado de un trabajo | Consulta HTTP periódica |

Una conversación, la actualización de un panel o la terminación de un entrenamiento pueden emplear mecanismos distintos. La necesidad de notificar no exige por sí sola una arquitectura de microservicios.

## 3. Criterios de elección y limitaciones

Los webhooks requieren un receptor accesible y un acuerdo sobre autenticidad, reintentos y respuestas. WebSocket mantiene conexiones y exige gestionar desconexiones, recursos y equilibrio de carga. Cuando basta una actualización esporádica, una consulta periódica puede simplificar la operación.

La entrega, el orden y la conservación de mensajes dependen de la solución concreta. WebSocket no proporciona por sí mismo un historial persistente ni recuperación tras reconectar. Una conexión activa tampoco demuestra que una acción de negocio haya terminado correctamente.

## 4. Estándares, convenciones y herramientas

El contrato de comunicación debe seleccionar y documentar:

- HTTP para webhooks y RFC 6455 para WebSocket.
- Esquema, identificador, tipo y versión de cada mensaje.
- Identificación de emisor, destinatario y operación relacionada.
- Reglas de confirmación, reintento, orden y caducidad.
- Autenticación y validación de integridad apropiadas al proveedor.

Las [buenas prácticas de webhooks de GitHub](https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks) ofrecen una implementación de referencia. Sus cabeceras, plazos y reglas específicas no constituyen un estándar universal.

## 5. Buenas prácticas

La idempotencia es la propiedad que permite repetir una operación sin multiplicar su efecto previsto. Cuando pueden llegar duplicados, el receptor debe reconocerlos y evitar efectos repetidos. También debe prever mensajes retrasados, fuera de orden o incompatibles con el estado actual.

El receptor debe validar el origen y el contenido antes de procesar. Los proveedores que firman entregas requieren verificar la firma según su contrato; véase la [validación de entregas de GitHub](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries). Si se confirma la recepción antes de terminar el trabajo, debe existir una estrategia de persistencia y recuperación coherente.

## 6. Integración con otras tecnologías

Los servicios de Python o Node.js pueden recibir webhooks y mantener canales WebSocket. Las tareas largas suelen beneficiarse de trabajadores independientes. La interfaz debe distinguir recepción, ejecución y finalización, y reconstruir el estado tras una desconexión mediante una fuente fiable.

## 7. Decisiones para el documento técnico

La propuesta debe identificar productores, consumidores, mensajes y transporte. Debe concretar latencia admisible, persistencia, duplicados, orden, reintentos, control de acceso y recuperación. La elección se justificará por las necesidades del intercambio y la capacidad operativa, evitando prometer entregas o procesamiento exactamente una vez sin un diseño que los respalde.
