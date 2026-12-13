# Redis

| Campo | Valor |
|---|---|
| Categoría | Calidad, operación y almacenamiento auxiliar |
| Ámbitos | Caché, estado temporal, coordinación y mensajería |
| Referencia | Redis; capacidades según versión, configuración y cliente |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

Redis es un sistema de almacenamiento y procesamiento de estructuras de datos que trabaja principalmente en memoria y permite configurar persistencia. Sus estructuras incluyen cadenas, hashes, listas, conjuntos y flujos, entre otras. Véase el [catálogo oficial de tipos de datos](https://redis.io/docs/latest/develop/data-types/).

Una caché es una copia de información que permite acelerar accesos evitando repetir una consulta o cálculo. Redis puede desempeñar ese papel, pero sus usos no se limitan a él. Debe definirse si conserva información reconstruible o si participa en el almacenamiento de estados que no se pueden perder.

## 2. Capacidades y papel en una solución

Redis puede reducir lecturas repetidas, conservar sesiones, gestionar contadores o apoyar intercambios entre componentes. Su incorporación requiere una función concreta.

| Necesidad | Papel posible |
|---|---|
| Consultas o cálculos repetidos | Caché de resultados |
| Estado compartido entre instancias | Sesiones o información temporal |
| Distribución de notificaciones | Publicación y suscripción |
| Historial de mensajes procesables | Streams con políticas de consumo |

Puede apoyar aplicaciones, procesos de datos y servicios de IA. Al guardar resultados de modelos debe distinguirse entre respuestas reutilizables y resultados ligados a identidad, permisos o contexto.

## 3. Criterios de elección y limitaciones

Conviene considerarlo cuando una medición demuestra beneficios de acceso rápido o existe una necesidad de estado compartido. Introducirlo añade un servicio, consumo de memoria, vigilancia y decisiones de recuperación. Una aplicación sencilla puede funcionar adecuadamente sin caché externa.

Los datos en caché pueden quedar desactualizados. La expiración limita su vida, pero no garantiza que reflejen inmediatamente cada cambio del origen. Las políticas de expulsión por memoria disponible también pueden eliminar información; deben ser compatibles con el uso previsto.

Redis no debe convertirse en almacenamiento principal por accidente. La durabilidad depende de su configuración y de los fallos que se pretenda soportar.

## 4. Estándares, convenciones y herramientas

El proyecto debe establecer convenciones operativas y de acceso:

- Nombres de claves y separación entre usos.
- Formato y versión de valores serializados.
- Tiempos de expiración e invalidación.
- Límites de memoria y políticas de expulsión.
- Privilegios, protección de conexiones y credenciales.
- Bibliotecas cliente compatibles y gestión de conexiones.

El patrón cache-aside consiste en que la aplicación consulte la caché y recupere del origen lo que no encuentre. Su [documentación oficial](https://redis.io/docs/latest/develop/use-cases/cache-aside/) sirve de referencia para diseñar lecturas e invalidación; no elimina los problemas de concurrencia.

## 5. Buenas prácticas

La aplicación debe decidir cómo se comporta si Redis no está disponible. Cuando la caché es prescindible, el acceso al origen necesita límites para evitar una sobrecarga repentina. Las claves deben incluir el contexto que determine la validez del resultado y evitar cruces entre usuarios.

La persistencia puede utilizar instantáneas RDB o registros AOF, con costes y ventanas de pérdida diferentes. Debe probarse la recuperación de la configuración elegida, según la [documentación de persistencia](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).

## 6. Integración y mensajería

Redis se utiliza desde Python, Node.js y numerosos frameworks. Debe evitarse mezclar sin planificación una caché expulsable con estados cuya pérdida sea inaceptable.

Pub/Sub distribuye mensajes a suscriptores conectados y ofrece entrega como máximo una vez, sin recuperación de mensajes perdidos. Streams permite otros patrones con conservación y seguimiento del consumo, que requieren configuración y gestión explícitas. Véase [Pub/Sub de Redis](https://redis.io/docs/latest/develop/use-cases/pub-sub/).

## 7. Decisiones para el documento técnico

La propuesta debe justificar su función, datos, tamaños, expiración y tolerancia a pérdida o desactualización. Debe fijar políticas de memoria, persistencia, recuperación y seguridad. En mensajería especificará garantías y tratamiento de duplicados; en caché, invalidación, medición del beneficio y comportamiento ante fallos.
