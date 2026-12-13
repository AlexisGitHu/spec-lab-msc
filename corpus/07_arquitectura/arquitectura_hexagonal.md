# Arquitectura hexagonal

| Campo | Valor |
|---|---|
| Categoría | Arquitectura de software |
| Ámbitos | Aplicaciones con reglas y múltiples interfaces o integraciones |
| Referencia | Arquitectura de puertos y adaptadores |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

La arquitectura hexagonal es una forma de organizar software que separa las capacidades de la aplicación de los mecanismos externos que permiten utilizarlas. También se denomina arquitectura de puertos y adaptadores.

Un puerto es un contrato de interacción definido en términos de la aplicación. Un adaptador es una implementación que conecta ese contrato con una tecnología o interfaz concreta. La propuesta original permite acceder a la aplicación desde distintas interfaces y probarla de forma aislada; el hexágono no exige seis componentes. Véase [Alistair Cockburn: Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture).

## 2. Capacidades y papel en una solución

Esta arquitectura permite mantener reglas estables cuando cambian interfaces, almacenamiento o proveedores. Una misma capacidad puede ser utilizada desde una API, una línea de comandos o un proceso programado.

| Elemento | Responsabilidad posible |
|---|---|
| Núcleo de aplicación | Coordinar un caso de uso y aplicar sus reglas |
| Puerto de entrada | Exponer una operación significativa |
| Adaptador de entrada | Traducir una petición externa a esa operación |
| Puerto de salida | Describir una colaboración requerida |
| Adaptador de salida | Acceder a almacenamiento, mensajería o servicios |

Puede aplicarse a gestión de información, procesamiento científico o sistemas con modelos de IA. No obliga a desplegar cada parte por separado.

## 3. Criterios de elección y limitaciones

Conviene considerarla cuando existen reglas importantes, varias entradas o integraciones sustituibles y una necesidad clara de pruebas independientes. Permite contener dependencias, pero no convierte cualquier proveedor en intercambiable sin esfuerzo.

Su coste incluye contratos, transformaciones y coordinación entre componentes. Para scripts breves o aplicaciones con poca lógica puede introducir más trabajo del que evita. La separación debe responder a responsabilidades y variaciones reales, no a crear interfaces para cada función.

## 4. Estándares, convenciones y herramientas

La arquitectura hexagonal es una orientación de diseño, no un estándar que imponga nombres de carpetas. Las convenciones habituales son:

- Inversión de dependencias.
- Separación entre lógica de aplicación e infraestructura.
- Puertos expresados mediante contratos de comportamiento.
- Inyección de colaboradores.
- Pruebas de casos de uso y de adaptadores.

La guía de [arquitectura hexagonal de AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/hexagonal-architecture.html) describe la separación y sus implicaciones. Las convenciones de código deben ajustarse al lenguaje y al framework utilizados.

## 5. Buenas prácticas

El núcleo debe expresar operaciones y reglas sin depender directamente de HTTP, esquemas de un proveedor o detalles de una base de datos. Los adaptadores traducen formatos externos y errores técnicos a contratos comprensibles para la aplicación.

Los puertos deben ser pequeños y responder a necesidades reales. Una abstracción excesivamente genérica puede ocultar capacidades necesarias y dificultar el diseño. Los límites transaccionales, la autorización y los errores deben tener responsables explícitos; la separación en carpetas no resuelve esas decisiones.

Las pruebas con sustitutos permiten comprobar reglas de forma aislada, pero deben complementarse con pruebas de integración que verifiquen el comportamiento real de los adaptadores.

## 6. Integración con otras tecnologías

Los frameworks web pueden actuar como entrada; un ORM, un proveedor de modelos o una biblioteca de mensajería pueden formar parte de adaptadores de salida. No es necesario reproducir todo el framework dentro de una capa propia.

Este diseño puede existir dentro de un monolito o de un servicio independiente. La distribución del sistema y la dirección de las dependencias son decisiones distintas.

## 7. Decisiones para el documento técnico

La propuesta debe identificar reglas que se desea aislar, casos de uso, puertos, adaptadores y límites de transacción. Debe justificar qué cambios previstos compensan el coste de separación y cómo se comprobarán los contratos. También indicará qué dependencias externas quedan fuera del núcleo y qué simplificaciones se adoptan conscientemente.
