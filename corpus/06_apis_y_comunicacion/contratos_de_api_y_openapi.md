# Contratos de API y OpenAPI

| Campo | Valor |
|---|---|
| Categoría | APIs y comunicación |
| Ámbitos | Integración de aplicaciones, servicios y herramientas |
| Referencia | OpenAPI; versión de especificación compatible con las herramientas |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

Un contrato de API es la descripción de las operaciones y reglas de intercambio que un servicio ofrece a sus consumidores. Define entradas, salidas, errores, autenticación y comportamiento esperado. Permite coordinar implementaciones sin depender de sus detalles internos.

OpenAPI es una especificación para describir APIs HTTP mediante un documento procesable por herramientas, habitualmente en YAML o JSON. Puede representar rutas, operaciones, parámetros, esquemas y requisitos de seguridad. La [especificación oficial](https://spec.openapis.org/oas/v3.2.1.html) establece su estructura; describir un requisito no equivale a implementarlo o comprobarlo automáticamente.

## 2. Capacidades y papel en una solución

El contrato sirve como referencia compartida entre quienes desarrollan y consumen un servicio. Es aplicable a interfaces web, aplicaciones móviles, procesos de datos, servicios de inferencia y sistemas externos.

Las herramientas pueden generar documentación, clientes, servidores de prueba y validaciones a partir de OpenAPI. Estos resultados reducen trabajo repetitivo, pero requieren revisión. Un cliente generado no demuestra que el servidor respete las reglas de negocio ni que todos los casos de error estén cubiertos.

## 3. Criterios de elección y limitaciones

OpenAPI resulta especialmente útil cuando varios consumidores necesitan una descripción verificable de una API HTTP. Puede redactarse antes de implementar el servicio o generarse desde su código; en ambos enfoques debe evitarse que documentación e implementación diverjan.

No sustituye la explicación de procesos, permisos detallados, garantías transaccionales o decisiones de arquitectura. Los intercambios asíncronos y protocolos de mensajes pueden requerir contratos adicionales. Tampoco basta con declarar tipos: importa qué significa cada campo y cuándo puede cambiar.

## 4. Estándares, convenciones y herramientas

El proyecto debe fijar las referencias que aplicará y comprobar su compatibilidad:

- Versión concreta de OpenAPI y herramientas compatibles.
- Semántica HTTP, según RFC 9110.
- JSON Schema y dialecto admitido cuando corresponda.
- Formato de errores, por ejemplo Problem Details, RFC 9457.
- Convenciones de nombres, identificadores de operación y versionado.

JSON Schema es un vocabulario para describir y validar estructuras JSON. Su relación con OpenAPI depende de la versión y el dialecto utilizado; véase la [introducción oficial a JSON Schema](https://json-schema.org/overview/what-is-jsonschema). No deben trasladarse reglas entre versiones sin comprobarlas.

## 5. Buenas prácticas

El contrato debe documentar campos obligatorios, ausencia de valores, límites, paginación, filtros y respuestas de error relevantes. En trabajos prolongados conviene distinguir la aceptación de una solicitud de la finalización del proceso. Los ejemplos de documentación deben evitar datos personales y credenciales reales.

La compatibilidad debe evaluarse desde los consumidores. Eliminar un campo, hacerlo obligatorio o cambiar su significado puede romper una integración; incluso añadir valores a una enumeración puede afectar a clientes estrictos. Se deben revisar los cambios y comprobar el comportamiento real mediante pruebas de contrato.

## 6. Integración con otras tecnologías

Frameworks como FastAPI o herramientas de Django y Node.js pueden producir o utilizar descripciones OpenAPI. Las interfaces TypeScript pueden aprovechar clientes generados, pero los tipos estáticos no validan por sí solos datos recibidos durante la ejecución.

La autenticación declarada debe corresponder con los controles del servicio. La autorización sobre cada recurso requiere implementación y pruebas específicas, aunque no pueda expresarse íntegramente en el documento.

## 7. Decisiones para el documento técnico

La propuesta debe identificar consumidores, operaciones, esquemas, errores y mecanismos de identidad. También fijará versión de OpenAPI, fuente principal del contrato, publicación, validación y política de cambios. Se justificará la generación de clientes o documentación según el número de integraciones y la necesidad de mantenerlas coherentes.
