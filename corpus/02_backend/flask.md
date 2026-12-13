# Flask

| Campo | Información |
|---|---|
| Categoría | Framework web de Python |
| Ámbitos | Aplicaciones web, APIs e interfaces de servicios |
| Referencia | Documentación estable de Flask; comprobar servidor y extensiones |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Flask es un framework web de Python que proporciona un núcleo reducido y permite incorporar capacidades mediante extensiones**. Incluye gestión de solicitudes, rutas, respuestas e integración con plantillas.

El término **microframework** describe ese alcance del núcleo; no impone un tamaño máximo a las aplicaciones. El proyecto debe seleccionar componentes de persistencia, validación y otras funciones cuando los necesite. [Decisiones de diseño de Flask](https://flask.palletsprojects.com/en/stable/design/).

Flask utiliza WSGI, una interfaz entre aplicaciones Python y servidores web. El servidor de desarrollo no debe utilizarse como servidor de producción. [Despliegue oficial](https://flask.palletsprojects.com/en/stable/deploying/).

## 2. Capacidades y papel en una solución

Flask puede proporcionar acceso web a funcionalidades implementadas en Python.

| Necesidad | Función posible |
|---|---|
| Páginas web | Generar respuestas mediante plantillas. |
| API | Exponer operaciones y resultados. |
| Herramienta de datos | Añadir una interfaz a procesos o consultas. |
| Servicio de IA | Recibir peticiones y coordinar inferencia o servicios externos. |

El framework no entrena modelos ni define automáticamente esquemas, permisos o documentación de API. Estas capacidades dependen de bibliotecas, extensiones y decisiones explícitas.

## 3. Criterios de elección y limitaciones

Estos criterios son recomendaciones del corpus:

- Considerarlo cuando interese una base web sencilla y seleccionar el resto de componentes.
- Valorar la experiencia del equipo y el mantenimiento de las extensiones.
- Compararlo con frameworks orientados a contratos de API o con soluciones más integradas si esas funciones dominan el proyecto.
- No añadirlo a scripts o experimentos que no necesiten una interfaz HTTP.

Las vistas asíncronas permiten esperar varias operaciones de entrada y salida, pero una solicitud sigue ocupando un trabajador en el modelo WSGI habitual. Añadir `async` no convierte Flask en un servidor de concurrencia ilimitada ni acelera cálculos intensivos. [Asincronía en Flask](https://flask.palletsprojects.com/en/stable/async-await/).

## 4. Estándares, convenciones y herramientas

Las referencias aplicables deben delimitarse por responsabilidad:

- HTTP y WSGI para comunicación y ejecución.
- PEP 8 y PEP 257 para Python.
- Convenciones de configuración, plantillas y organización de Flask.
- Esquemas y contrato OpenAPI si se desarrolla una API.
- Análisis, formato y pruebas seleccionados por el equipo.

Las convenciones de una extensión no son obligatorias para todas las aplicaciones Flask. Debe comprobarse su compatibilidad con el framework y el entorno de ejecución.

## 5. Buenas prácticas

Estas recomendaciones favorecen una aplicación comprobable y mantenible:

- Separar funciones del dominio de rutas y plantillas.
- Mantener configuración de desarrollo y producción diferenciada.
- Validar entradas y comprobar permisos en operaciones protegidas.
- No guardar secretos en el código ni mostrar depuración a usuarios externos.
- Cerrar conexiones y recursos con un ciclo de vida definido.
- Diseñar respuestas de error consistentes y pruebas de casos límite.
- Delegar trabajos prolongados en un mecanismo explícito cuando necesiten recuperación o seguimiento.

Las tareas iniciadas dentro de una vista asíncrona no deben asumirse como trabajos duraderos. La documentación recomienda mecanismos adecuados para ejecutarlas fuera del ciclo de la solicitud. [Limitaciones de las tareas asíncronas](https://flask.palletsprojects.com/en/stable/async-await/).

## 6. Integración con otras tecnologías

Una **extensión** añade funcionalidades al framework. Puede facilitar acceso a datos, autenticación u otras tareas, pero implica dependencias y configuración adicionales.

Flask puede combinarse con bases de datos, interfaces independientes y bibliotecas científicas. Deben definirse contratos, tiempos de espera, memoria y límites de ejecución. El despliegue debe elegir un servidor adecuado y configurar su relación con proxies cuando existan.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar funciones de Flask, versión, extensiones, estructura, validación, permisos, pruebas y servidor.

También se decidirá cómo gestionar persistencia y trabajo prolongado. Las referencias oficiales respaldan las capacidades y limitaciones; la comparación con otros frameworks es una recomendación del corpus basada en las necesidades, no en una preferencia universal.
