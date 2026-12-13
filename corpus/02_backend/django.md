# Django

| Campo | Información |
|---|---|
| Categoría | Framework web de Python |
| Ámbitos | Aplicaciones web, gestión de información y servicios |
| Referencia | Documentación de Django 5.2; verificar la rama elegida |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Django es un framework web de Python que integra componentes habituales para construir aplicaciones con datos persistentes**. Incluye encaminamiento de solicitudes, modelos, acceso a datos, plantillas y una interfaz administrativa.

El **ORM** es una capa que relaciona objetos del programa con estructuras de una base de datos. Las **migraciones** son cambios versionados del esquema. Django proporciona herramientas para ambas tareas, que siguen requiriendo diseño y revisión. [Visión general oficial](https://docs.djangoproject.com/en/5.2/intro/overview/).

Una aplicación Django es un módulo funcional dentro del proyecto. Esta organización permite agrupar capacidades, pero no obliga a desplegar cada una como servicio independiente.

## 2. Capacidades y papel en una solución

Django puede proporcionar la estructura de una aplicación y coordinar servicios especializados.

| Necesidad | Aportación posible |
|---|---|
| Gestión de información | Modelos, consultas, formularios y administración. |
| Interfaz web | Generación de páginas mediante plantillas. |
| Acceso a servicios | Operaciones HTTP y respuestas para otros componentes. |
| Sistemas con IA | Gestión de usuarios, datos, resultados y acceso a servicios de modelos. |

Django REST Framework es una extensión independiente para desarrollar APIs; no debe atribuirse al núcleo de Django toda su funcionalidad. La administración incorporada se orienta al uso administrativo, no sustituye automáticamente la interfaz del producto.

## 3. Criterios de elección y limitaciones

Los siguientes son criterios del corpus para evaluar su encaje:

- Considerarlo cuando varias capacidades web integradas reduzcan el trabajo de coordinación.
- Valorar su organización para aplicaciones con reglas, usuarios y persistencia.
- Comparar con frameworks centrados en APIs si solo se necesita exponer unas pocas operaciones.
- Evitar añadir una aplicación web completa a un entrenamiento o script que no la requiera.

La integración aporta convenciones y dependencias que el equipo debe conocer. El ORM no elimina el coste de consultas ineficientes. El rendimiento de cargas numéricas o modelos depende de las bibliotecas y recursos utilizados, no del framework web.

## 4. Estándares, convenciones y herramientas

Las **convenciones** son acuerdos que favorecen una organización consistente. Referencias relevantes:

- PEP 8 y PEP 257 para Python.
- [Filosofía de diseño de Django](https://docs.djangoproject.com/en/5.2/misc/design-philosophies/).
- Convenciones de modelos, vistas, plantillas y migraciones de la versión seleccionada.
- Formato, análisis y pruebas definidos por el equipo.

La terminología de Django no coincide exactamente con la de todos los frameworks MVC: sus vistas gestionan solicitudes y sus plantillas representan información. Las guías de contribución al propio Django no son obligaciones universales para aplicaciones externas.

## 5. Buenas prácticas

Estas recomendaciones deben adaptarse a las capacidades utilizadas:

- Organizar aplicaciones por responsabilidad y mantener dependencias explícitas.
- Evitar repetir reglas en formularios, vistas y tareas; situarlas en un lugar reutilizable.
- Revisar migraciones y comprobar su efecto antes de aplicarlas a datos importantes.
- Medir consultas y evitar accesos repetitivos innecesarios.
- Mantener secretos fuera del repositorio y separar configuración de desarrollo y producción.
- Comprobar permisos y validaciones aunque exista una interfaz administrativa.
- Usar trabajos externos para cálculos largos cuando el servicio necesite responder y recuperarse de fallos.

La separación y la reducción de duplicaciones se apoyan en la [filosofía de diseño](https://docs.djangoproject.com/en/5.2/misc/design-philosophies/); la organización concreta es decisión del proyecto.

## 6. Integración con otras tecnologías

La **integración** establece contratos entre Django y sus colaboradores. Puede combinarse con una base de datos compatible, una interfaz independiente y servicios de inferencia o procesamiento.

Se debe comprobar el soporte real del motor y sus funcionalidades; todos los motores no se comportan de forma idéntica. Una API para otro frontend requiere decidir formatos, autenticación y gestión de errores, con o sin extensiones.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar qué capacidades integradas se necesitan. Se especificarán versión, aplicaciones, datos, migraciones, interfaz, permisos y estrategia de pruebas.

También se decidirá si hacen falta extensiones, trabajos externos o servicios separados. Las fuentes enlazadas describen el framework; las comparaciones y prioridades son recomendaciones del corpus y no presuponen un tipo concreto de producto.
