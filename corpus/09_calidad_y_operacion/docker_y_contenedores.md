# Docker y contenedores

| Campo | Información |
|---|---|
| Categoría | Empaquetado y ejecución |
| Ámbitos | Aplicaciones, servicios y procesos de datos |
| Referencia | Documentación de Docker; comprobar plataforma y modalidad |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Docker es un conjunto de herramientas para construir, distribuir y ejecutar aplicaciones mediante contenedores**. Un contenedor ejecuta procesos con aislamiento y recursos definidos. Una imagen es el paquete a partir del cual se crean esos contenedores.

Los contenedores comparten el núcleo del sistema que los ejecuta; no equivalen a máquinas virtuales completas. En determinados sistemas de escritorio puede existir una máquina virtual intermedia. El aislamiento requiere configuración y no constituye una garantía absoluta de seguridad. [Concepto de contenedor](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/).

Un **Dockerfile** describe cómo construir una imagen. No sustituye la declaración de dependencias de la aplicación ni garantiza por sí solo una construcción reproducible.

## 2. Capacidades y papel en una solución

Docker puede reducir diferencias de empaquetado y facilitar la ejecución de componentes.

| Necesidad | Aportación posible |
|---|---|
| Desarrollo | Entornos con dependencias definidas. |
| Pruebas | Servicios auxiliares y ejecuciones controladas. |
| Distribución | Imágenes identificables para distintas etapas. |
| Procesamiento | Ejecución de trabajos con bibliotecas y configuración conocidas. |

Docker Compose permite describir varios servicios, redes y volúmenes. Puede facilitar su coordinación, pero no garantiza alta disponibilidad ni escalado distribuido automático. [Documentación de Compose](https://docs.docker.com/compose/).

## 3. Criterios de elección y limitaciones

Estas orientaciones son recomendaciones del corpus:

- Considerarlo si la instalación y las diferencias entre entornos generan problemas relevantes.
- Valorar su utilidad cuando varios servicios deben ejecutarse de forma coordinada.
- Comparar con un entorno virtual o ejecución nativa para procesos sencillos.
- Comprobar compatibilidad de sistema, arquitectura y aceleradores cuando existan.

Una imagen no contiene necesariamente todos los datos, secretos ni controladores del equipo anfitrión. Las cargas con GPU requieren soporte adecuado del entorno. Empaquetar una aplicación no corrige automáticamente vulnerabilidades, errores o dependencias desactualizadas.

## 4. Estándares, convenciones y herramientas

Las referencias deben definir cómo construir y operar las imágenes:

- Sintaxis de Dockerfile y configuración de Compose.
- Versionado de imágenes y dependencias.
- Convenciones para servicios, redes, volúmenes y registros.
- Análisis de imágenes y controles de construcción seleccionados.
- Política de actualización y procedencia de imágenes base.

Una **etiqueta** identifica una referencia de imagen que puede cambiar; un **digest** identifica un contenido concreto. La política debe equilibrar trazabilidad y actualizaciones de seguridad. [Buenas prácticas de construcción](https://docs.docker.com/build/building/best-practices/).

## 5. Buenas prácticas

Estas recomendaciones reducen exposición y complejidad operativa:

- Seleccionar imágenes base mantenidas y dependencias necesarias.
- Evitar introducir credenciales en capas, archivos o historial de construcción.
- Ejecutar con permisos limitados cuando resulte posible.
- Definir límites de recursos y tratamiento de señales de parada.
- Separar datos persistentes del ciclo de vida del contenedor.
- Comprobar salud real del servicio, no solo que exista un proceso.
- Reconstruir y verificar imágenes cuando cambien dependencias.

Las imágenes pequeñas pueden reducir superficie y transferencia, pero deben conservar lo necesario para ejecutar y diagnosticar el servicio. [Recomendaciones de Docker](https://docs.docker.com/build/building/best-practices/).

## 6. Integración y persistencia

Un **volumen** es un mecanismo de almacenamiento gestionado fuera de la capa escribible del contenedor. Puede conservar datos al reemplazarlo, pero no constituye por sí mismo una copia de seguridad. [Volúmenes](https://docs.docker.com/engine/storage/volumes/).

La integración debe definir puertos, redes, configuración, secretos y datos. Publicar un puerto expone un servicio según la configuración del anfitrión; no debe suponerse que un contenedor lo protege. Las bases de datos requieren procedimientos consistentes de copia y restauración.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar contenedores e identificar imágenes, versiones, construcción, recursos, almacenamiento y redes.

Se concretarán pruebas, actualizaciones, permisos y despliegue. Los beneficios dependen del procedimiento completo; Docker no garantiza por sí solo portabilidad ilimitada ni reproducibilidad de experimentos. Las fuentes oficiales fundamentan mecanismos y las decisiones de adopción pertenecen al proyecto.
