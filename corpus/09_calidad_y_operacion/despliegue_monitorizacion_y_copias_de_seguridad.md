# Despliegue, monitorización y copias de seguridad

| Campo | Valor |
|---|---|
| Categoría | Calidad y operación |
| Ámbitos | Aplicaciones, servicios, sistemas de datos y cargas de IA |
| Referencia | Publicación, observación y recuperación de sistemas |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

El despliegue es el proceso de poner una versión del software y su configuración en un entorno de ejecución. La monitorización es la recogida y evaluación de señales que permiten conocer su estado. Una copia de seguridad es una copia recuperable de información destinada a restaurarla tras una pérdida o alteración.

Estas actividades conectan las decisiones de desarrollo con la continuidad del servicio. Su complejidad debe ajustarse al impacto de una interrupción y a la información que deba conservarse.

## 2. Capacidades y papel en una solución

El despliegue permite publicar cambios; la monitorización ayuda a detectar problemas; la recuperación permite restablecer un estado utilizable. Son relevantes tanto en aplicaciones interactivas como en procesos programados o servicios de modelos.

Las métricas son medidas numéricas agregables; los registros describen sucesos; las trazas relacionan operaciones a través de componentes. Latencia, tráfico, errores y saturación son señales útiles para servicios, según la [guía de monitorización de Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/). En procesos por lotes también importan finalización, retraso y calidad de resultados.

## 3. Criterios de elección y limitaciones

La solución puede ir desde un despliegue sencillo en un servidor hasta una plataforma gestionada. Deben considerarse disponibilidad, carga, experiencia del equipo, costes y necesidad de recursos especializados.

La redundancia mejora continuidad en determinados fallos, pero no sustituye las copias. Una réplica puede reproducir un borrado erróneo. Del mismo modo, recibir una respuesta de un proceso no demuestra que el usuario pueda completar una operación importante.

Una herramienta de monitorización no garantiza alertas útiles: hay que definir qué condición requiere actuar y quién la atenderá.

## 4. Estándares, convenciones y herramientas

El proyecto debe acordar prácticas operativas proporcionadas a su riesgo:

- Artefactos y configuración identificables por versión.
- Automatización de despliegues y comprobaciones posteriores.
- Registros estructurados y correlación de operaciones.
- Objetivos de servicio y alertas accionables.
- Políticas de copias, retención y restauración.
- Procedimientos de incidentes y responsabilidades.

El RPO es la pérdida máxima de datos aceptable expresada como intervalo temporal. El RTO es el tiempo objetivo para recuperar el servicio. Ambos deben definirse a partir de necesidades reales, sin asignar valores arbitrarios.

## 5. Buenas prácticas

Cada despliegue debe permitir identificar qué cambió y comprobar operaciones representativas. El retorno a una versión anterior debe contemplar migraciones y datos: revertir código no deshace necesariamente una modificación incompatible del esquema.

Las copias deben incluir los elementos necesarios para reconstruir el sistema, con acceso controlado y separación respecto al fallo que se desea cubrir. La frecuencia, conservación y ubicación dependen de los objetivos de recuperación. Restaurar periódicamente demuestra su utilidad mejor que comprobar solo la creación del archivo.

Los gestores ofrecen mecanismos distintos. PostgreSQL documenta copias lógicas, físicas y archivado continuo, con requisitos propios, en su [guía de copia y restauración](https://www.postgresql.org/docs/current/backup.html). No deben copiarse archivos de una base activa sin seguir un procedimiento compatible.

## 6. Integración con otras tecnologías

Docker puede empaquetar aplicaciones, mientras que bases de datos y almacenamiento necesitan gestión persistente independiente del ciclo del contenedor. Las tareas largas requieren conservar estados y resultados si deben recuperarse tras una interrupción.

En sistemas con IA se deben identificar modelos, configuraciones y datos necesarios para volver a ofrecer el servicio. Los registros operativos deben evitar exposición innecesaria de información sensible.

## 7. Decisiones para el documento técnico

La propuesta debe indicar alojamiento, publicación, responsables, comprobaciones y recuperación ante despliegues fallidos. También definirá señales, alertas, copias, retención, RPO y RTO. Debe justificar cómo se verificará una restauración completa y qué dependencias externas limitan la recuperación.
