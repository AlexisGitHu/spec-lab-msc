# TypeScript

| Campo | Información |
|---|---|
| Categoría | Lenguaje de programación |
| Ámbitos | Interfaces, servicios, herramientas y bibliotecas |
| Referencia | Documentación oficial; fijar compilador y entorno de ejecución |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**TypeScript es un lenguaje basado en JavaScript que incorpora un sistema de tipos para analizar el código antes de su ejecución**. Habitualmente se transforma en JavaScript para ejecutarse en un navegador o entorno compatible.

El **tipado estático** es la comprobación de la compatibilidad entre operaciones y tipos antes de ejecutar el programa. Una interfaz de tipos describe la forma esperada de un objeto. Estas declaraciones no convierten los datos externos en datos válidos ni sustituyen las comprobaciones de ejecución. [Manual oficial](https://www.typescriptlang.org/docs/handbook/intro.html).

TypeScript ayuda a expresar contratos, detectar incompatibilidades y modificar código con apoyo de herramientas. No proporciona por sí mismo interfaz gráfica, servidor, almacenamiento ni controles de seguridad.

## 2. Capacidades y papel en una solución

TypeScript puede compartir lenguaje y definiciones entre componentes, siempre que cada uno respete sus límites de ejecución.

| Ámbito | Función posible |
|---|---|
| Interfaz | Componentes, formularios, navegación e interacción. |
| Servidor | APIs y coordinación de servicios sobre un entorno como Node.js. |
| Herramientas | Automatización, clientes de servicios y extensiones. |
| Aplicaciones con IA | Interfaz, integración de modelos y procesamiento de respuestas mediante bibliotecas compatibles. |

Compartir tipos entre cliente y servidor facilita la coordinación, pero no garantiza que una respuesta de red cumpla el contrato declarado.

## 3. Criterios de elección y limitaciones

Los siguientes criterios son propuestas del corpus para valorar el coste de adopción.

- Priorizarlo cuando existan contratos de datos relevantes, cambios frecuentes o colaboración entre desarrolladores.
- Valorar su adopción si las bibliotecas necesarias ofrecen definiciones de tipos mantenidas.
- Comparar su beneficio con el esfuerzo de configuración en scripts muy pequeños.
- No seleccionarlo para acelerar cálculos por el mero hecho de añadir tipos: el rendimiento depende del código y del entorno.

El **modo estricto** agrupa comprobaciones adicionales del compilador. Activarlo ayuda a detectar problemas, pero sus reglas pueden evolucionar; actualizar el compilador puede exigir cambios. [Opción strict](https://www.typescriptlang.org/tsconfig/strict.html).

## 4. Estándares, convenciones y herramientas

Las **convenciones de estilo** son acuerdos del equipo; no existe una única guía obligatoria para todas las aplicaciones TypeScript. Referencias y herramientas:

- Sistema de tipos: manual oficial de TypeScript.
- Configuración: `tsconfig.json` y modo `strict`.
- Análisis: [ESLint con typescript-eslint](https://typescript-eslint.io/getting-started/).
- Formato: [Prettier](https://prettier.io/docs/).
- Nombres, documentación y estructura: convención declarada por el proyecto.

Las guías para contribuir al compilador TypeScript no deben presentarse como normas universales para sus usuarios.

## 5. Buenas prácticas

Las **buenas prácticas** siguientes son recomendaciones del corpus para conservar la utilidad del tipado:

- Validar datos externos antes de tratarlos como información fiable.
- Reservar `any`, que desactiva comprobaciones, para excepciones justificadas; analizar primero los valores desconocidos.
- Evitar conversiones de tipo utilizadas solo para silenciar errores del compilador.
- Separar la representación pública de datos de los detalles internos.
- Comprobar tipos y ejecutar pruebas; son verificaciones complementarias.
- Fijar versiones compatibles de compilador, bibliotecas y herramientas.

## 6. Integración con otras tecnologías

Un **contrato de API** define operaciones y datos intercambiados entre componentes. TypeScript puede representar esos contratos y consumir servicios escritos en otros lenguajes, incluido Python.

El documento técnico debe concretar módulos, plataforma y formato de intercambio. Los tipos compartidos no deben transportar credenciales ni exponer datos internos al navegador. Las bibliotecas elegidas deben funcionar en el entorno previsto; una biblioteca de servidor no es automáticamente compatible con el navegador.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar qué componentes usarán TypeScript, qué entorno los ejecutará y qué grado de comprobación se exigirá.

Se definirán compilador, configuración estricta, convenciones, validación externa, estrategia de pruebas y mantenimiento de contratos. Si el beneficio frente a JavaScript no está justificado, se registrará como alternativa pendiente. Las referencias enlazadas describen capacidades; las prioridades de elección son recomendaciones del corpus.
