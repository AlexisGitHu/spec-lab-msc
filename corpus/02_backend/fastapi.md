# FastAPI

| Campo | Información |
|---|---|
| Categoría | Framework de APIs en Python |
| Ámbitos | Servicios, integración de sistemas e interfaces de modelos |
| Referencia | Documentación oficial; fijar FastAPI, Pydantic y servidor compatibles |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**FastAPI es un framework de Python orientado a construir APIs HTTP a partir de declaraciones de tipos**. Una API es una interfaz que permite a otros componentes solicitar operaciones e intercambiar datos.

FastAPI integra validación mediante Pydantic, generación de contratos OpenAPI y mecanismos para compartir dependencias entre operaciones. Una dependencia es una función o recurso que una operación necesita, como obtener una conexión o identificar al usuario. [Características oficiales](https://fastapi.tiangolo.com/features/).

Pydantic valida estructuras y restricciones declaradas; no garantiza la corrección de las reglas de negocio. El framework tampoco selecciona automáticamente la base de datos ni la estrategia de autenticación.

## 2. Capacidades y papel en una solución

FastAPI puede actuar como frontera de acceso a funcionalidades de Python.

| Necesidad | Función posible |
|---|---|
| Servicios de aplicación | Recibir datos, validar solicitudes y devolver resultados. |
| Inferencia | Exponer predicciones de un modelo previamente cargado. |
| Asistentes | Comunicar una interfaz con servicios de conversación o recuperación. |
| Procesos largos | Recibir solicitudes y permitir consultar el estado de trabajos externos. |

El **endpoint** es un punto de acceso definido por una ruta y una operación HTTP. No debe concentrar todas las responsabilidades: puede delegar reglas, persistencia y cálculos en otros componentes.

## 3. Criterios de elección y limitaciones

Los siguientes criterios son orientaciones del corpus:

- Considerarlo cuando se necesite una API en Python con contratos y validación explícitos.
- Valorar su integración con bibliotecas de datos o modelos ya seleccionadas.
- Compararlo con soluciones más integradas si se requieren administración, formularios y gestión web convencional.
- No añadirlo a un proceso local que no necesite acceso mediante red.

La **concurrencia asíncrona** permite alternar operaciones mientras esperan entrada o salida. Una llamada bloqueante dentro de una operación asíncrona puede impedir ese beneficio. El cálculo intensivo requiere evaluar procesos, bibliotecas y recursos; declarar `async` no lo acelera. [Concurrencia en FastAPI](https://fastapi.tiangolo.com/async/).

## 4. Estándares, convenciones y herramientas

Las referencias deben distinguir contratos de comunicación, convenciones y elecciones del equipo:

- HTTP y OpenAPI para operaciones y documentación.
- PEP 8 y PEP 257 para código y docstrings de Python.
- Esquemas Pydantic para entradas y salidas.
- Herramientas de formato, análisis y pruebas seleccionadas por el proyecto.

FastAPI utiliza estándares abiertos, pero generar documentación no implica que el contrato sea adecuado ni que sus permisos estén correctamente implementados. [Características oficiales](https://fastapi.tiangolo.com/features/).

## 5. Buenas prácticas

Estas recomendaciones del corpus buscan mantener claros los límites del servicio:

- Separar esquemas de entrada, salida y almacenamiento para evitar exposición accidental de campos.
- Validar reglas de negocio además de tipos y formatos.
- Comprobar autorización en cada operación protegida.
- Gestionar conexiones y recursos con un ciclo de vida definido.
- Evitar bloquear operaciones asíncronas con bibliotecas incompatibles.
- Establecer tiempos de espera y respuestas de error consistentes.
- Derivar trabajos costosos a un mecanismo adecuado cuando se necesiten durabilidad, control o reintentos.

Las tareas auxiliares ejecutadas en el proceso web no deben asumirse como un sistema duradero de trabajos. La documentación distingue estas tareas de las necesidades de procesamiento pesado. [Tareas en segundo plano](https://fastapi.tiangolo.com/tutorial/background-tasks/).

## 6. Integración con otras tecnologías

La **integración** define cómo el servicio coordina clientes, almacenamiento y cálculo. FastAPI puede recibir solicitudes de interfaces, scripts u otros servicios y utilizar bibliotecas de Python para resolverlas.

Deben concretarse el servidor de ejecución, conexiones, autenticación y despliegue. Al cargar modelos se estimará la memoria por proceso y la concurrencia admisible. El framework no garantiza que duplicar procesos reduzca el tiempo de inferencia.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar por qué se necesita una API y qué responsabilidades tendrá. Se fijarán versiones, operaciones, esquemas, permisos, errores, persistencia, concurrencia y pruebas.

Si existen trabajos largos, se decidirá cómo iniciarlos, identificarlos, consultar su estado y recuperar fallos. Las capacidades descritas proceden de las fuentes oficiales; las recomendaciones de organización son criterios del corpus, sujetos a los requisitos.
