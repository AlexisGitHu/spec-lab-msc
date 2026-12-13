# React

| Campo | Información |
|---|---|
| Categoría | Biblioteca para interfaces de usuario |
| Ámbitos | Interfaces interactivas y visualización de información |
| Referencia | Documentación oficial; fijar versiones de React y sus integraciones |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**React es una biblioteca de JavaScript para construir interfaces de usuario mediante componentes**. Un componente es una unidad de interfaz con lógica y presentación propias.

Las **props** son datos recibidos por un componente; el **estado** es información que este conserva para representar cambios. React permite describir la interfaz correspondiente a esos datos y actualizarla cuando cambian. JSX es una sintaxis utilizada habitualmente para expresar la estructura visual dentro del código. [Introducción oficial](https://react.dev/learn).

React no incorpora por sí solo todas las decisiones de una aplicación: navegación, acceso a datos, autenticación y despliegue requieren diseño y, según el caso, herramientas adicionales.

## 2. Capacidades y papel en una solución

React puede actuar como capa de interacción sin determinar las tecnologías del resto del sistema.

| Necesidad | Aportación posible |
|---|---|
| Formularios y edición | Componentes reutilizables y actualización del estado. |
| Paneles y visualización | Presentación de datos procedentes de servicios. |
| Conversación | Interfaz de mensajes, estados de espera y resultados. |
| Gestión de procesos | Seguimiento de trabajos y consulta de resultados. |

Una interfaz React puede conectarse a servicios escritos en Python, JavaScript u otros lenguajes. No entrena modelos ni sustituye la lógica del servidor por el hecho de representar sus resultados.

## 3. Criterios de elección y limitaciones

Los criterios siguientes son recomendaciones del corpus, no requisitos de React.

- Considerarlo cuando la interfaz tenga interacción frecuente y componentes reutilizables.
- Comparar el beneficio con HTML y plantillas para páginas sencillas con poca interacción.
- Valorar experiencia del equipo y coste de mantener dependencias.
- Definir la estrategia de renderizado, es decir, dónde y cuándo se genera la representación inicial de la interfaz.

El renderizado en cliente, servidor o durante la construcción requiere decisiones de infraestructura diferentes. React no garantiza por sí solo accesibilidad, posicionamiento en buscadores ni buen rendimiento. Para procesos sin interfaz gráfica, puede no aportar valor.

## 4. Estándares, convenciones y herramientas

Las **reglas de React** establecen condiciones de uso que afectan a la corrección; las convenciones de formato son acuerdos separados. Referencias:

- [Rules of React](https://react.dev/reference/rules).
- Reglas de Hooks y complemento oficial de ESLint.
- Convenciones de JavaScript o TypeScript adoptadas.
- Formato consistente, por ejemplo mediante Prettier.
- Requisitos de accesibilidad seleccionados para la interfaz.

Un **Hook** es una función que permite utilizar capacidades de React desde componentes o desde otros Hooks. Deben respetarse las reglas específicas de cada API y versión.

## 5. Buenas prácticas

Las prácticas siguientes combinan reglas oficiales con recomendaciones de organización.

- Mantener el renderizado sin efectos secundarios y no modificar directamente props o estado, conforme a las reglas de React.
- Evitar almacenar varias copias del mismo dato sin definir cuál es la referencia válida.
- Separar presentación, acceso a servicios y transformaciones cuando facilite comprobar cada parte.
- Mostrar estados de carga, error y ausencia de resultados.
- Comprobar navegación por teclado, etiquetas y comportamiento de formularios.
- Medir antes de añadir optimizaciones que compliquen el código.

La pureza del renderizado y el tratamiento del estado están documentados en las [reglas oficiales](https://react.dev/reference/rules).

## 6. Integración con otras tecnologías

Un **contrato de comunicación** define los datos y operaciones compartidos con el servidor. Debe establecerse cómo se obtienen, actualizan y presentan esos datos.

El servidor debe validar entradas y permisos aunque la interfaz ya los compruebe. Las credenciales privadas no deben incluirse en el código enviado al navegador. La integración debe contemplar errores de red, cancelaciones y actualizaciones concurrentes.

## 7. Decisiones para el documento técnico

Una **decisión técnica** sobre React debe justificar la necesidad de interacción y concretar lenguaje, estrategia de renderizado, navegación, estado, comunicación, accesibilidad y pruebas.

También se identificarán bibliotecas adicionales, versiones y responsabilidades del servidor. Estas decisiones no deben inferirse automáticamente del nombre React. Las reglas enlazadas son referencias oficiales; los criterios de elección son síntesis del corpus.
