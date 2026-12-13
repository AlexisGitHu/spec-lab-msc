# Accesibilidad web

| Campo | Información |
|---|---|
| Categoría | Calidad e interacción web |
| Ámbitos | Sitios, aplicaciones, herramientas y contenido web |
| Referencia | WCAG 2.2, WAI y prácticas ARIA; concretar alcance y nivel |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

La **accesibilidad web es la capacidad de las personas, incluidas aquellas con discapacidad, para percibir, comprender y utilizar contenido y funcionalidades web**. Afecta a estructura, interacción, contenido y comportamiento, no solo a la apariencia.

Las **tecnologías de asistencia** son herramientas que facilitan el acceso, como lectores de pantalla o sistemas alternativos de entrada. Una interfaz debe ofrecer información y operaciones que estos mecanismos puedan interpretar.

Las **WCAG** son pautas del W3C con criterios verificables, organizadas alrededor de contenido perceptible, operable, comprensible y robusto. Sus niveles A, AA y AAA agrupan exigencias de conformidad. [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

## 2. Capacidades y papel en una solución

La accesibilidad introduce criterios de diseño y comprobación en cualquier interfaz web, con independencia del lenguaje o framework.

| Necesidad | Aspecto que debe resolverse |
|---|---|
| Acceso a información | Estructura comprensible y alternativas adecuadas. |
| Operación | Controles utilizables mediante distintos mecanismos de entrada. |
| Formularios | Etiquetas, instrucciones y errores interpretables. |
| Cambios dinámicos | Estados y resultados comunicados sin desorientar. |

Estas decisiones también afectan a paneles de datos, asistentes y herramientas de ejecución de procesos. Una respuesta correcta puede resultar inutilizable si no se puede localizar, leer o activar con los mecanismos del usuario.

## 3. Criterios de adopción y limitaciones

Los siguientes criterios son recomendaciones del corpus:

- Definir requisitos desde el diseño y comprobar recorridos completos.
- Seleccionar bibliotecas por su comportamiento real, no por una etiqueta comercial de accesibilidad.
- Identificar contenido externo y componentes que limiten el cumplimiento previsto.
- Ajustar prioridades a los usuarios y tareas, manteniendo explícito el objetivo de conformidad.

Un resultado favorable de una herramienta automática no acredita por sí solo accesibilidad completa. Se necesitan comprobaciones humanas y, cuando sea posible, participación de usuarios con diferentes necesidades. [Evaluación de accesibilidad, WAI](https://www.w3.org/WAI/test-evaluate/).

## 4. Estándares, convenciones y herramientas

Las referencias tienen alcances diferentes y deben utilizarse de manera complementaria:

- WCAG 2.2 y nivel de conformidad seleccionado.
- Semántica de HTML y comportamiento de controles nativos.
- WAI-ARIA y su guía de prácticas para componentes que lo necesiten.
- Herramientas automáticas, pruebas de teclado y tecnologías de asistencia seleccionadas.
- Convenciones de contenido, mensajes y navegación del proyecto.

**ARIA es un conjunto de roles, estados y propiedades que comunica semántica a tecnologías de asistencia**. No añade por sí solo interacción de teclado ni convierte un elemento en un control completo. Debe preferirse HTML nativo cuando cubra la necesidad. [Prácticas ARIA](https://www.w3.org/WAI/ARIA/apg/practices/read-me-first/).

## 5. Buenas prácticas

Estas recomendaciones permiten concretar el diseño en comportamientos observables:

- Mantener una jerarquía de encabezados y nombres de controles comprensibles.
- Asociar etiquetas, instrucciones y errores a los campos correspondientes.
- Conservar un orden lógico de navegación y un foco visible.
- Evitar comunicar información únicamente mediante color.
- Probar ampliación, diferentes pantallas y contenido de longitud variable.
- Ofrecer alternativas apropiadas para información visual o sonora.
- Revisar diálogos, cambios de página y actualizaciones para no perder la posición del usuario.

El **foco** identifica el elemento que recibe la interacción de teclado. Gestionarlo exige mantener continuidad y evitar movimientos inesperados. Los formularios deben facilitar detectar y corregir errores, además de indicar que existen. [Tutorial de formularios de WAI](https://www.w3.org/WAI/tutorials/forms/).

## 6. Integración con otras tecnologías

Un **componente accesible** combina semántica, comportamiento y presentación adecuados en su contexto. Utilizar React, Vue u otro framework no garantiza esas propiedades.

En contenido dinámico deben coordinarse interfaz, estados de red y mensajes. Una conversación generada debe conservar estructura, permitir revisar respuestas y comunicar cambios sin anuncios continuos innecesarios. Las bibliotecas y contenido de terceros deben incluirse en la evaluación de los recorridos donde intervengan.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe fijar versión de las pautas, nivel, alcance, recorridos, componentes, pruebas y responsables.

También se registrarán limitaciones conocidas y evidencias necesarias para comprobar mejoras. No debe confundirse adoptar una guía con haber demostrado conformidad. Las fuentes enlazadas fundamentan criterios y métodos; la selección de herramientas y prioridades es una decisión del proyecto.
