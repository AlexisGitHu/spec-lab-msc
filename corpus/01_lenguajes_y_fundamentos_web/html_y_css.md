# HTML y CSS

| Campo | Información |
|---|---|
| Categoría | Lenguajes de marcado y presentación |
| Ámbitos | Documentos e interfaces web |
| Referencia | HTML Living Standard y módulos CSS; comprobar navegadores |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**HTML es un lenguaje de marcado que describe la estructura y el significado del contenido web**. Sus elementos representan encabezados, párrafos, enlaces, formularios y otras partes del documento. [Estándar HTML](https://html.spec.whatwg.org/multipage/).

**CSS es un lenguaje que define la presentación de los documentos**, como distribución, tipografía, color y espaciado. La cascada es el mecanismo que resuelve qué declaraciones se aplican cuando concurren varias reglas. [Referencia de CSS del W3C](https://www.w3.org/Style/CSS/Overview.en.html).

HTML y CSS no sustituyen un lenguaje de programación para reglas de negocio. Proporcionan estructura y presentación, aunque puedan utilizarse junto a plantillas o componentes que generen el documento.

## 2. Capacidades y papel en una solución

Estas tecnologías forman la base de muchas interfaces, con independencia del lenguaje del servidor.

| Necesidad | Aportación |
|---|---|
| Información | Documentos, instrucciones y resultados estructurados. |
| Interacción básica | Formularios y controles con comportamiento nativo. |
| Presentación | Distribución y consistencia visual. |
| Diferentes pantallas | Adaptación del contenido al espacio disponible. |

El **diseño adaptable** ajusta la disposición a las características del dispositivo y del contenido. No consiste únicamente en reducir tamaños: debe conservar lectura, navegación y operabilidad. [Diseño adaptable en MDN](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design).

## 3. Criterios de elección y limitaciones

Los siguientes criterios son recomendaciones del corpus:

- Utilizar HTML y CSS cuando la salida deba consultarse o manejarse en un navegador.
- Valorar páginas estáticas o plantillas cuando la interacción no requiera un framework de componentes.
- Incorporar JavaScript cuando hagan falta comportamientos adicionales, sin reemplazar controles nativos innecesariamente.
- No añadir una interfaz web a procesos que solo necesitan ejecución automática o consola.

La presentación visual no garantiza accesibilidad. Una página puede verse correctamente y resultar difícil de usar con teclado o tecnologías de asistencia. Tampoco debe suponerse que todos los navegadores soportan cualquier propiedad reciente de CSS.

## 4. Estándares, convenciones y herramientas

Las referencias separan requisitos de la plataforma y acuerdos de organización:

- HTML Living Standard de WHATWG.
- Módulos y niveles de CSS del W3C.
- WCAG 2.2 como referencia de accesibilidad cuando se adopte.
- Validación de marcado y análisis de CSS mediante herramientas seleccionadas.
- Convenciones de nombres y organización de estilos definidas por el equipo.

Una convención de clases no es una norma del navegador. Las guías de un framework visual tampoco sustituyen la semántica de HTML. [Guía de estructura de contenido](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content).

## 5. Buenas prácticas

Estas recomendaciones favorecen interfaces comprensibles y mantenibles:

- Elegir elementos por su significado y no solo por su apariencia.
- Asociar etiquetas con controles y conservar una jerarquía de encabezados coherente.
- Mantener visibles el foco y los estados de interacción.
- Evitar depender únicamente del color para comunicar información.
- Probar textos largos, ampliación, diferentes anchuras y navegación por teclado.
- Reutilizar decisiones de espaciado, color y tipografía sin añadir reglas contradictorias.
- Evitar distribuciones rígidas que oculten contenido cuando cambie su tamaño.

Estas pautas complementan, pero no sustituyen, una evaluación de accesibilidad del producto completo.

## 6. Integración con otras tecnologías

Una **plantilla** combina una estructura predefinida con datos para generar contenido. HTML y CSS pueden producirse desde un servidor o desde bibliotecas de interfaz.

La integración debe controlar el tratamiento de contenido externo. Escapar texto evita que se interprete como marcado; permitir HTML requiere una política específica. Los formularios necesitan validación en el servidor cuando envían operaciones o datos protegidos, aunque el navegador ya compruebe algunos campos.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe definir generación de páginas, navegadores, diseño adaptable, organización de estilos y requisitos de accesibilidad.

También se decidirán componentes adicionales, pruebas visuales y tratamiento de contenido externo. Las fuentes enlazadas establecen características de la plataforma; la elección de bibliotecas visuales y convenciones es una decisión del proyecto justificada por sus necesidades.
