# Git y control de versiones

| Campo | Valor |
|---|---|
| Categoría | Calidad y operación |
| Ámbitos | Desarrollo colaborativo, documentación y configuración |
| Referencia | Git y convenciones de colaboración del proyecto |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

El control de versiones es la gestión del historial de cambios de un conjunto de archivos. Git es un sistema distribuido que permite mantener ese historial, comparar estados y coordinar modificaciones. Puede utilizarse localmente sin depender de una plataforma de alojamiento.

Un commit es un registro de un estado del proyecto y su relación con estados anteriores. Una rama es una referencia que permite desarrollar una línea de cambios. Un repositorio remoto es otro repositorio con el que se intercambia información. La [introducción oficial al control de versiones](https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control) explica el modelo distribuido.

## 2. Capacidades y papel en una solución

Git permite relacionar modificaciones con decisiones, revisar propuestas y recuperar versiones anteriores de archivos registrados. Es útil para código, documentación, contratos de API, migraciones y determinadas configuraciones.

La plataforma de alojamiento puede añadir revisión mediante solicitudes de integración, incidencias y automatización. Estas funciones no son todas parte de Git. Un repositorio conserva aquello que se ha registrado y distribuido; no reemplaza las copias de bases de datos, servicios ni archivos externos.

## 3. Criterios de elección y limitaciones

Git suele encajar cuando interesa un historial verificable y colaboración sobre archivos. El flujo de trabajo debe ajustarse al equipo y a la frecuencia de entrega; no todos los proyectos necesitan numerosas ramas permanentes.

Los archivos binarios grandes y los conjuntos de datos voluminosos requieren valorar almacenamiento especializado y referencias desde el repositorio. Introducirlos sin estrategia puede dificultar clonaciones y mantenimiento.

La fusión automática combina cambios textuales, pero no demuestra que el resultado sea funcionalmente correcto. Dos modificaciones pueden integrarse sin conflictos visibles y, aun así, introducir un error.

## 4. Estándares, convenciones y herramientas

Las convenciones deben ser explícitas y proporcionadas al proyecto:

- Nombres de ramas y política de integración.
- Mensajes de commit claros y cambios coherentes.
- Revisión de propuestas y comprobaciones automatizadas.
- Etiquetas para identificar entregas cuando corresponda.
- Reglas de exclusión de archivos.

No existe un único flujo obligatorio. La [documentación sobre registro de cambios](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository) describe el área de preparación, que permite seleccionar qué modificaciones forman parte de un commit. Las normas del equipo complementan ese mecanismo.

## 5. Buenas prácticas

Los commits deben agrupar cambios comprensibles y explicar su intención. Antes de registrar o integrar conviene revisar diferencias, detectar archivos accidentales y ejecutar comprobaciones relevantes. Los cambios pequeños facilitan la revisión, siempre que conserven una unidad lógica.

Los archivos ignorados son aquellos que Git deja fuera de determinados procesos de descubrimiento de archivos no registrados. Añadir una ruta a `.gitignore` no elimina un archivo ya registrado ni borra su historial; véase el [manual de gitignore](https://git-scm.com/docs/gitignore).

Los secretos deben mantenerse fuera del repositorio. Si una credencial se ha expuesto, debe revocarse o rotarse; borrar el archivo no invalida las copias existentes. Las reescrituras de historial compartido requieren coordinación porque afectan al trabajo de otras personas.

## 6. Integración con otras tecnologías

Git puede activar procesos de pruebas, construcción y despliegue mediante una plataforma de automatización. El identificador del commit ayuda a relacionar un artefacto publicado con su código.

En proyectos de datos e IA, el repositorio puede registrar código y metadatos que referencien versiones de datos y modelos. Conservar solo el código puede ser insuficiente para reproducir un resultado.

## 7. Decisiones para el documento técnico

La propuesta debe definir alojamiento, permisos, flujo de cambios, revisión y requisitos de integración. Debe identificar qué se versiona, qué se excluye y dónde se conservan artefactos grandes. También concretará etiquetado, relación con despliegues y recuperación del repositorio, sin confundir esta última con la recuperación completa de la aplicación.
