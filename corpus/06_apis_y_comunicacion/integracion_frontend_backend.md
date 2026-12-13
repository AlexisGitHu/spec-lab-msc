# Integración entre frontend y backend

| Campo | Información |
|---|---|
| Categoría | Comunicación entre interfaz y servicios |
| Ámbitos | Aplicaciones web, paneles y asistentes con interfaz |
| Referencia | HTTP, contratos de API y políticas del navegador |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

El **frontend es el componente que presenta información y gestiona la interacción del usuario**. El **backend es el componente que ejecuta operaciones de servidor, aplica reglas y controla acceso a recursos**.

Su **integración** define cómo intercambian solicitudes, resultados, identidad y errores. Pueden desplegarse juntos o por separado y utilizar lenguajes distintos.

Un **contrato de API** especifica operaciones, datos y respuestas compartidos. Debe incluir validaciones, errores y compatibilidad, además del caso satisfactorio. El contrato no tiene por qué reproducir las tablas ni los objetos internos del servidor.

## 2. Capacidades y papel en una solución

La integración permite utilizar capacidades del servidor desde una interfaz comprensible.

| Necesidad | Responsabilidad compartida |
|---|---|
| Consultar datos | Solicitud, filtrado, presentación y actualización. |
| Modificar información | Validación, permisos, confirmación y errores. |
| Ejecutar trabajos | Inicio, identificación, seguimiento y resultados. |
| Conversación | Envío de mensajes y recepción de respuestas o estados. |

La validación de interfaz mejora la experiencia; el servidor debe repetir las comprobaciones necesarias para integridad y seguridad. Ocultar una opción no impide invocar una operación. [Seguridad de servicios REST, OWASP](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

## 3. Criterios de diseño y limitaciones

Las siguientes orientaciones son recomendaciones del corpus:

- Mantener una integración sencilla cuando una aplicación genere páginas y procese sus formularios.
- Separar interfaz y API cuando existan clientes, equipos o despliegues que lo justifiquen.
- Definir qué datos deben actualizarse y con qué frecuencia.
- Valorar consulta periódica o comunicación continua según latencia y carga necesarias.

Un **origen web** combina esquema, nombre de servidor y puerto. CORS es un mecanismo del navegador que controla el acceso a determinadas respuestas entre orígenes. No autentica usuarios ni bloquea por sí solo clientes externos al navegador. Las solicitudes con credenciales requieren configuración compatible; no deben resolverse abriendo indiscriminadamente todos los orígenes. [Guía CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS).

## 4. Estándares, convenciones y herramientas

Los acuerdos deben hacer previsibles solicitudes y resultados:

- Semántica HTTP y contrato OpenAPI si se adopta.
- Formatos de datos, fechas, unidades e identificadores.
- Respuestas de error, paginación y ordenación.
- Política de autenticación, cookies y orígenes permitidos.
- Versionado y compatibilidad con clientes.
- Herramientas de pruebas de contrato y recorridos completos.

La elección de una biblioteca cliente no sustituye estos acuerdos. Un tipo declarado en TypeScript no comprueba automáticamente los datos recibidos.

## 5. Buenas prácticas

Estas recomendaciones reducen fallos de coordinación:

- Mostrar estados de carga, ausencia de datos y error diferenciados.
- Evitar que una respuesta antigua sobrescriba una consulta más reciente.
- Definir cancelación, tiempos de espera y reintentos.
- No repetir automáticamente operaciones con efectos sin controlar duplicados.
- Mantener secretos privados en el servidor y limitar información enviada al navegador.
- Coordinar actualizaciones de caché después de modificar datos.
- Probar expiración de sesión, desconexión y respuestas parciales.

La **API Fetch** permite realizar solicitudes desde JavaScript. Una respuesta HTTP de error no provoca necesariamente el rechazo de su promesa: debe comprobarse el estado. Cancelar la espera del cliente tampoco demuestra que el servidor haya cancelado la operación. [Uso de Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch).

## 6. Identidad, trabajos y despliegue

La **autorización** decide qué acciones puede realizar una identidad sobre un recurso. Debe aplicarse en el servidor a cada operación protegida. Si se utilizan credenciales enviadas automáticamente por el navegador, deben evaluarse controles contra solicitudes fraudulentas.

Un **trabajo asíncrono** continúa fuera del ciclo inmediato de solicitud y respuesta. Puede requerir identificador, estado, resultado y política de recuperación. La interfaz debe distinguir aceptación del trabajo y finalización correcta.

El despliegue debe definir direcciones públicas, comunicación interna, cifrado y configuración por entorno. Ninguno de estos aspectos se deduce únicamente del framework de interfaz.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe describir contratos, identidad, límites, estados de interfaz, errores, actualización y compatibilidad.

Se concretarán orígenes, credenciales, trabajos largos y pruebas de integración. Las capacidades de navegador y controles se apoyan en las fuentes enlazadas; las preferencias de organización son recomendaciones del corpus que deben responder a requisitos reales.
