# Node.js

| Campo | Información |
|---|---|
| Categoría | Entorno de ejecución de JavaScript |
| Ámbitos | Servicios, herramientas, automatización e integración |
| Referencia | Documentación oficial; fijar una versión mantenida compatible |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Node.js es un entorno de ejecución que permite utilizar JavaScript fuera del navegador**. Proporciona acceso a capacidades como archivos, red y procesos, además de ejecutar el lenguaje. No es un framework web ni un lenguaje distinto. [Introducción oficial](https://nodejs.org/learn/getting-started/introduction-to-nodejs).

El **bucle de eventos** coordina la ejecución de tareas y sus continuaciones. Muchas operaciones de entrada y salida pueden completarse sin bloquear la espera de otras solicitudes. Esto no convierte todo el código en paralelo ni elimina el coste de los cálculos intensivos. [Bucle de eventos y bloqueos](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop).

Un **paquete** agrupa código reutilizable y sus metadatos. Los paquetes externos amplían capacidades, pero requieren revisar mantenimiento y compatibilidad.

## 2. Capacidades y papel en una solución

Node.js puede ejecutar lógica de servidor o herramientas locales.

| Necesidad | Función posible |
|---|---|
| Servicios HTTP | Recibir solicitudes directamente o mediante un framework. |
| Integración | Coordinar APIs, datos y servicios externos. |
| Herramientas | Procesar archivos, automatizar tareas y construir interfaces. |
| Sistemas con IA | Conectar clientes y modelos o ejecutar bibliotecas compatibles. |

El uso de Node.js para construir una interfaz no implica que deba ser también su servidor de producción. Algunas herramientas generan archivos que posteriormente sirve otra infraestructura.

## 3. Criterios de elección y limitaciones

Estas orientaciones del corpus relacionan el entorno con la carga prevista:

- Considerarlo cuando el equipo utilice JavaScript o TypeScript y sus bibliotecas cubran la necesidad.
- Valorar su modelo asíncrono para coordinación de operaciones con esperas de red.
- Medir tareas de cálculo y evaluar procesos, trabajadores o servicios especializados cuando corresponda.
- Comparar con alternativas si la parte principal depende de un ecosistema científico diferente.

Bloquear el bucle de eventos con trabajo prolongado puede afectar a otras solicitudes. Deben limitarse operaciones costosas y evitar procesamiento sin control de entradas grandes. [Recomendaciones de Node.js](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop).

## 4. Estándares, convenciones y herramientas

Las referencias deben distinguir lenguaje, ejecución y herramientas:

- ECMAScript para JavaScript.
- APIs y política de versiones de Node.js.
- Módulos ESM o CommonJS según compatibilidad.
- Convenciones de TypeScript si se utiliza.
- ESLint, formato y pruebas seleccionados por el proyecto.
- Declaración de dependencias y archivo de bloqueo del gestor de paquetes.

Un **archivo de bloqueo** registra resoluciones concretas de dependencias. Facilita instalaciones consistentes, pero no sustituye la compatibilidad del sistema operativo ni la revisión de actualizaciones.

## 5. Buenas prácticas

Estas recomendaciones buscan controlar concurrencia y dependencias:

- Gestionar errores de operaciones asíncronas y definir tiempos de espera.
- Evitar APIs bloqueantes en rutas críticas de servicios concurrentes.
- Limitar tamaño y coste del procesamiento de entradas externas.
- Separar transporte, lógica y acceso a datos.
- Mantener configuración y secretos fuera del código compartido.
- Definir cierre ordenado de conexiones y trabajos al detener el proceso.
- Revisar dependencias y medir recursos antes de aumentar concurrencia.

Una respuesta rápida no garantiza que el trabajo haya quedado persistido. Los procesos que deban sobrevivir a reinicios necesitan un mecanismo explícito de seguimiento y recuperación.

## 6. Integración con otras tecnologías

Un **contrato de integración** define datos, operaciones y errores entre componentes. Node.js puede utilizar bases de datos y servicios desarrollados en otros lenguajes.

Las APIs del navegador y las del servidor son distintas. Deben comprobarse paquetes, sistema de módulos y mecanismos de autenticación. TypeScript puede ayudar a analizar contratos antes de ejecutar, pero no elimina la validación de datos externos.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar responsabilidades, versión, lenguaje, módulos, dependencias, framework si procede y despliegue.

También se definirán límites, errores, pruebas y tratamiento de trabajos costosos. Las capacidades están descritas en las fuentes oficiales; los criterios comparativos son recomendaciones del corpus y no garantizan rendimiento para una carga sin medir.
