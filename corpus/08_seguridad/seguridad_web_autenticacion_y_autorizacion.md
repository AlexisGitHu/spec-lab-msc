# Seguridad web, autenticación y autorización

| Campo | Información |
|---|---|
| Categoría | Seguridad de aplicaciones y servicios |
| Ámbitos | Interfaces web, APIs y acceso a información o procesos |
| Referencia | Guías OWASP y protocolos citados; revisar según amenazas y entorno |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

La **seguridad de una aplicación es el conjunto de medidas que protege sus datos, operaciones y disponibilidad frente a accesos o comportamientos no autorizados**.

La **autenticación** comprueba la identidad de un solicitante. La **autorización** decide qué operaciones puede realizar sobre qué recursos. Estar identificado no concede acceso a toda la información. Los permisos deben comprobarse en cada operación protegida. [Autenticación](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) y [autorización](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), OWASP.

Una **amenaza** es una situación capaz de causar daño; un **control** es una medida para reducir su probabilidad o impacto. La selección de controles debe partir de datos, actores y operaciones concretas.

## 2. Capacidades y papel en una solución

Los controles se distribuyen entre aplicación, infraestructura y proveedores de identidad.

| Necesidad | Control que debe valorarse |
|---|---|
| Identificar personas o servicios | Mecanismo de autenticación apropiado. |
| Restringir datos y operaciones | Permisos por recurso y acción. |
| Proteger comunicaciones | Cifrado de transporte y validación de conexiones. |
| Evitar abuso | Límites, seguimiento y respuesta ante actividad anómala. |
| Diagnosticar incidentes | Registros útiles sin secretos ni datos innecesarios. |

Un asistente o servicio de modelos también requiere controlar acceso a documentos, resultados y recursos de ejecución. Ocultar una opción en la interfaz no impide invocar la operación directamente.

## 3. Criterios de elección y limitaciones

Una **sesión** mantiene la relación entre interacciones y una identidad autenticada. Un **token** es un dato utilizado como credencial o representación de una concesión de acceso.

La elección entre sesiones, tokens o identidad delegada depende de clientes, infraestructura, revocación y exposición. JWT es un formato de token; no implica cifrado del contenido ni sustituye la validación de emisor, destinatario y vigencia.

**OAuth 2.0** permite delegar autorización. **OpenID Connect** añade una capa de identidad sobre OAuth 2.0. No deben confundirse sus funciones. [Especificación de OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html).

La autenticación multifactor combina factores de identificación distintos. Debe valorarse según el riesgo, especialmente en accesos privilegiados. Ningún mecanismo aislado elimina todos los riesgos.

## 4. Estándares, guías y convenciones

Las referencias deben utilizarse según su alcance:

- Guías OWASP de autenticación, autorización y seguridad REST.
- OpenID Connect y OAuth cuando se adopte identidad delegada.
- Guías OWASP de almacenamiento de contraseñas y gestión de sesiones.
- Política del proyecto sobre permisos, secretos, registros y conservación.

Las guías son recomendaciones técnicas; no constituyen por sí mismas una certificación ni garantizan cumplimiento legal.

## 5. Buenas prácticas

Estas medidas deben ajustarse al riesgo y verificarse:

- Denegar por defecto y conceder los permisos mínimos necesarios.
- Comprobar acceso a cada recurso, incluso cuando su identificador sea difícil de adivinar.
- Almacenar contraseñas mediante funciones de hash específicas: transformaciones diseñadas para dificultar recuperar la entrada. Deben incorporar salt, un valor aleatorio por contraseña; no guardar texto claro ni usar cifrado reversible como mecanismo habitual. [Guía OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- Proteger sesiones, expiración y cierre; configurar cookies según el contexto. [Gestión de sesiones](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
- Validar entradas y evitar incorporar valores externos directamente a consultas o contenido ejecutable.
- Proteger operaciones frente a solicitudes fraudulentas cuando se utilicen credenciales enviadas automáticamente por el navegador.
- Mantener secretos fuera del código y probar accesos permitidos y denegados.

## 6. Integración con otras tecnologías

Una **frontera de confianza** separa componentes con diferentes permisos o garantías. Datos del navegador, servicios y documentos deben validarse según esa frontera.

CORS controla determinados accesos entre orígenes en el navegador; no autoriza usuarios. En recuperación documental, los filtros de permisos deben proceder de identidad verificada y aplicarse antes de entregar contexto al modelo. [Seguridad REST de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe identificar actores, datos sensibles, amenazas, autenticación, permisos, sesiones, secretos y auditoría.

Se definirán pruebas, responsables y tratamiento de fallos. No deben prescribirse controles complejos sin justificar su necesidad, ni omitirse porque el sistema sea un prototipo. Las prioridades son recomendaciones del corpus sustentadas en las referencias enlazadas.
