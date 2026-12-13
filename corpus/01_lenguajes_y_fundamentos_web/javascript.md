# JavaScript

| Campo | Información |
|---|---|
| Categoría | Lenguaje de programación |
| Ámbitos | Interfaces, servicios, automatización e integración |
| Referencia | ECMAScript y APIs del entorno; comprobar compatibilidad |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**JavaScript es un lenguaje de programación de propósito general utilizado en navegadores y otros entornos de ejecución**. Permite organizar comportamiento mediante funciones, objetos, clases y módulos.

El **tipado dinámico** comprueba los tipos de los valores durante las operaciones. El núcleo del lenguaje se especifica mediante ECMAScript; las funciones disponibles para archivos, red o interfaz dependen además del entorno. El DOM es la representación programable de un documento web y no una capacidad universal de cualquier ejecución JavaScript. [Introducción de MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Introduction).

Una **promesa** representa el resultado futuro de una operación. La sintaxis `async` y `await` facilita coordinar operaciones asíncronas; no convierte automáticamente un cálculo en trabajo paralelo. [Guía de promesas](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Using_promises).

## 2. Capacidades y papel en una solución

JavaScript puede cubrir distintas responsabilidades según su entorno y bibliotecas.

| Ámbito | Función posible |
|---|---|
| Navegador | Interacción, formularios, visualización y acceso a servicios. |
| Servidor | APIs y coordinación de operaciones con un entorno como Node.js. |
| Herramientas | Automatización y procesamiento de información. |
| Soluciones de IA | Interfaces, consumo de modelos y ejecución compatible mediante bibliotecas adicionales. |

Compartir lenguaje entre cliente y servidor no obliga a compartir código ni permisos. El código enviado al navegador debe considerarse accesible al usuario.

## 3. Criterios de elección y limitaciones

Los siguientes criterios son recomendaciones del corpus:

- Considerarlo para interacción web y equipos con experiencia en su ecosistema.
- Valorar si las APIs del entorno y las bibliotecas cubren las operaciones necesarias.
- Comparar con TypeScript cuando los contratos de datos y el mantenimiento justifiquen comprobación estática.
- Medir tareas intensivas antes de seleccionar el entorno para cálculo científico o modelos.

Las conversiones implícitas de tipos pueden producir resultados inesperados. Las solicitudes externas pueden fallar, completarse fuera de orden o quedar pendientes. El diseño debe contemplar esos comportamientos y no asumir que una ejecución asíncrona siempre termina satisfactoriamente.

## 4. Estándares, convenciones y herramientas

Una **guía de estilo** establece acuerdos de presentación y organización. No existe una única guía obligatoria para todas las aplicaciones JavaScript. Referencias:

- Lenguaje: [especificación ECMAScript](https://tc39.es/ecma262/), contrastada con los entornos soportados.
- APIs: documentación del navegador o servidor elegido.
- Análisis: ESLint con reglas acordadas.
- Formato: Prettier u otra herramienta compatible.
- Nombres, módulos, documentación y pruebas: convenciones del proyecto.

Una funcionalidad presente en el borrador del estándar no debe darse por disponible en todos los entornos. Las herramientas de análisis y formato no sustituyen las pruebas funcionales.

## 5. Buenas prácticas

Estas recomendaciones reducen errores de coordinación y tratamiento de datos:

- Validar información externa antes de utilizarla.
- Evitar conversiones ambiguas y documentar unidades y formatos.
- Gestionar rechazos de promesas y establecer límites en operaciones de red.
- Separar interacción, acceso a servicios y reglas de negocio.
- No insertar contenido no fiable como HTML ejecutable.
- Controlar dependencias y probar navegadores o versiones realmente soportados.
- Evitar variables globales y modificaciones compartidas sin una responsabilidad clara.

La cancelación y los reintentos dependen de la API utilizada; no deben suponerse por el mero uso de promesas.

## 6. Integración con otras tecnologías

Un **contrato de intercambio** define operaciones, datos y errores entre componentes. JavaScript puede consumir APIs de otros lenguajes y utilizar JSON, un formato textual de intercambio de datos.

Deben acordarse fechas, valores ausentes y representaciones numéricas. Los valores JSON recibidos siguen necesitando validación. Un paquete que utiliza APIs de Node.js no es automáticamente utilizable en el navegador, aunque esté escrito en JavaScript.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe indicar responsabilidades, entornos soportados, sistema de módulos, convenciones, validación y pruebas.

También se concretarán bibliotecas, mantenimiento de dependencias y comportamiento ante fallos externos. Las fuentes enlazadas describen el lenguaje; las preferencias de selección y organización son recomendaciones del corpus y no presuponen una aplicación web completa.
