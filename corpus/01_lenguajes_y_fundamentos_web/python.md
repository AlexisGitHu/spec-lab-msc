# Python

| Campo | Información |
|---|---|
| Categoría | Lenguaje de programación |
| Ámbitos | Aplicaciones, automatización, datos e inteligencia artificial |
| Referencia | Python 3; comprobar compatibilidad de la versión elegida |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Python es un lenguaje de programación de propósito general y alto nivel** que permite organizar programas mediante funciones, clases y módulos. Un módulo es una unidad de código importable, habitualmente un archivo `.py`.

Sus características principales son la sintaxis legible, el tipado dinámico, la biblioteca estándar y un ecosistema de paquetes externos. El tipado dinámico significa que los objetos tienen tipos que se comprueban al ejecutar las operaciones. [Tutorial oficial](https://docs.python.org/3.13/tutorial/).

Las **anotaciones de tipos** son indicaciones sobre los datos esperados. Ayudan a documentar y analizar el código, pero no validan automáticamente los valores durante la ejecución. [Referencia de tipos](https://docs.python.org/3/library/typing.html).

## 2. Capacidades y papel en una solución

Python puede implementar componentes independientes o coordinar otros sistemas. Las capacidades especializadas suelen requerir bibliotecas adicionales.

| Ámbito | Función posible |
|---|---|
| Aplicaciones y servicios | Reglas de negocio, APIs, herramientas de consola e interfaces. |
| Automatización | Tratamiento de archivos y coordinación de tareas. |
| Datos y ciencia | Transformación, análisis, visualización y cálculo numérico. |
| Machine learning | Preparación de datos, entrenamiento, evaluación e inferencia con frameworks especializados. |
| Asistentes | Integración de modelos, conversaciones y recuperación documental. |

Elegir Python no determina la arquitectura, la interfaz, la base de datos ni el modelo de IA.

## 3. Criterios de elección y limitaciones

Los siguientes criterios son orientaciones del corpus y deben contrastarse con los requisitos.

| Situación | Criterio de selección |
|---|---|
| Bibliotecas adecuadas y equipo con experiencia | Python puede facilitar el desarrollo y mantenimiento. |
| Integración de datos, modelos y servicios | Evaluar compatibilidad, formatos y coste de coordinación. |
| Cálculo intensivo | Medir rendimiento y valorar bibliotecas optimizadas y recursos especializados. |
| Ejecución en navegador o dispositivo restringido | Comprobar si se necesita otra tecnología para ese componente. |
| Experimentos y modelos | Registrar entorno, datos y parámetros; una semilla no garantiza por sí sola reproducibilidad completa. |

La **programación asíncrona** organiza tareas para aprovechar esperas, como llamadas de red. No acelera por sí sola cálculos intensivos. [Referencia de asyncio](https://docs.python.org/3.13/library/asyncio.html).

## 4. Estándares, convenciones y herramientas

Una **convención** es un acuerdo de desarrollo. Las referencias aplicables incluyen:

- Estilo: [PEP 8](https://peps.python.org/pep-0008/).
- Docstrings: [PEP 257](https://peps.python.org/pep-0257/).
- Anotaciones: sistema de tipos de Python.
- Análisis y formato: [Ruff](https://docs.astral.sh/ruff/).
- Pruebas: [unittest](https://docs.python.org/3.13/library/unittest.html).

Las guías de estilo no son requisitos sintácticos. Las herramientas, reglas activadas y excepciones son decisiones del proyecto.

## 5. Buenas prácticas

Las **buenas prácticas** son recomendaciones que reducen problemas recurrentes. Este corpus propone:

- Separar responsabilidades en funciones y módulos para facilitar pruebas y reutilización.
- Validar entradas y gestionar errores concretos para detectar fallos sin ocultarlos.
- Declarar dependencias y configuración para reconstruir el entorno.
- Mantener credenciales fuera del código y de los registros.
- Probar casos normales, límites y errores; evaluar los modelos por separado cuando existan.
- Evitar añadir frameworks a procesos que pueden resolverse con una organización más sencilla.

## 6. Integración con otras tecnologías

La **integración** coordina componentes mediante contratos de datos y responsabilidades. Python puede conectarse a interfaces, bases de datos, bibliotecas científicas y servicios externos.

Deben definirse formatos, autenticación, tiempos de espera y tratamiento de errores. En cargas intensivas también deben comprobarse memoria, CPU, GPU y coste de transferir datos. La compatibilidad depende de las versiones y del entorno, no solo del lenguaje.

## 7. Decisiones para el documento técnico

Una **decisión técnica** es una elección explícita sobre la solución. Si se adopta Python, se concretarán sus responsabilidades, versión, bibliotecas, organización, convenciones, validación, pruebas y recursos de ejecución. En experimentos se añadirán criterios de trazabilidad y reproducción.

La versión debe contrastarse con su [estado de mantenimiento oficial](https://devguide.python.org/versions/). Las decisiones sin evidencia suficiente se identificarán como pendientes. Las fuentes enlazadas fundamentan las características; los criterios de selección son recomendaciones del corpus.
