# Arquitecturas cliente-servidor, monolitos y microservicios

| Campo | Valor |
|---|---|
| Categoría | Arquitectura de software |
| Ámbitos | Aplicaciones, servicios y sistemas distribuidos |
| Referencia | Organización, comunicación y unidades de despliegue |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

La arquitectura cliente-servidor es una organización en la que unos componentes solicitan capacidades y otros las ofrecen. Un cliente puede ser un navegador, un programa o un proceso automatizado.

Un monolito es una aplicación desplegada como una unidad principal. Un monolito modular mantiene límites internos entre funcionalidades aunque se publique conjuntamente. Los microservicios son servicios con responsabilidades delimitadas que pueden evolucionar y desplegarse de forma independiente.

Estas categorías describen aspectos distintos. Un sistema cliente-servidor puede tener un backend monolítico o varios servicios; un monolito puede disponer de réplicas y procesos auxiliares.

## 2. Capacidades y papel en una solución

La organización elegida condiciona comunicación, propiedad de datos, despliegue y operación. Puede aplicarse a aplicaciones interactivas, plataformas de procesamiento o servicios de modelos.

| Organización | Ventaja que puede aportar |
|---|---|
| Cliente-servidor | Compartir capacidades y centralizar controles |
| Monolito | Simplificar despliegue y coordinación interna |
| Monolito modular | Separar responsabilidades sin distribuirlas |
| Microservicios | Independizar cambios y recursos de capacidades delimitadas |

Estas ventajas dependen del diseño y del equipo. La [guía de microservicios de Microsoft](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices) explica tanto la autonomía como los costes de coordinación distribuida.

## 3. Criterios de elección y limitaciones

Un monolito modular suele ser una opción razonable cuando un equipo pequeño necesita iterar sobre un dominio que todavía cambia. Esta es una recomendación del corpus, no una regla universal. Debe revisarse si existen límites claros y necesidades de despliegue o escalado independientes.

Los microservicios pueden encajar con equipos autónomos y capacidades diferenciadas, pero añaden fallos parciales, comunicación remota, observabilidad y consistencia entre servicios. Dividir por tablas o crear numerosos servicios dependientes entre sí no garantiza autonomía.

El volumen de usuarios no determina por sí solo la arquitectura. Deben medirse cargas, costes y puntos de contención antes de distribuir funcionalidades.

## 4. Estándares, convenciones y herramientas

Estas arquitecturas no imponen un lenguaje ni una guía de estilo única. Las prácticas relevantes son:

- Límites funcionales y responsabilidades explícitas.
- Contratos de comunicación versionados.
- Propiedad y acceso controlado a los datos.
- Automatización de despliegue y pruebas.
- Registro de decisiones arquitectónicas.
- Observabilidad y gestión de fallos acordes al sistema.

Los [principios de diseño de Microsoft](https://learn.microsoft.com/en-us/azure/architecture/guide/design-principles/) ofrecen criterios para sistemas distribuidos. Deben adaptarse al contexto, sin convertir cada recomendación en infraestructura obligatoria.

## 5. Buenas prácticas

El diseño debe separar responsabilidades antes de separar procesos. En un monolito conviene impedir dependencias indiscriminadas entre módulos. En microservicios, el acceso a datos de otro servicio debe respetar contratos y propiedad, evitando un acoplamiento oculto mediante tablas compartidas.

La comunicación remota necesita tiempos límite y gestión de errores. Los reintentos deben considerar duplicados y no agravar una caída. Una operación que cruza servicios puede requerir compensaciones o estados intermedios; no debe prometerse una transacción global sin justificar su mecanismo.

## 6. Integración con otras tecnologías

Python y Node.js pueden implementar servidores monolíticos o servicios independientes. Docker facilita empaquetado, pero no convierte una aplicación en microservicios. Una cola puede separar trabajos prolongados del ciclo de petición sin obligar a redistribuir todo el sistema.

Las bases de datos, APIs y herramientas de monitorización se seleccionan después de concretar responsabilidades y garantías.

## 7. Decisiones para el documento técnico

La propuesta debe describir componentes, unidades de despliegue, comunicaciones y propiedad de datos. Justificará la opción mediante tamaño del equipo, ritmo de cambios, carga y disponibilidad. Debe explicar cómo se gestionan fallos, transacciones y evolución, además de qué señales motivarían revisar la arquitectura en el futuro.
