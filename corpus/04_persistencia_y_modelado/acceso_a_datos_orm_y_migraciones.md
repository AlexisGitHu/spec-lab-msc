# Acceso a datos, ORM y migraciones

| Campo | Información |
|---|---|
| Categoría | Integración con persistencia |
| Ámbitos | Aplicaciones y procesos con datos estructurados |
| Referencia | Documentación del motor, controlador y biblioteca elegidos |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

El **acceso a datos es el conjunto de operaciones mediante las que un programa consulta o modifica información persistente**. Un controlador proporciona la conexión con el motor y transmite consultas, parámetros y resultados.

Un **ORM, mapeo objeto-relacional, relaciona objetos del programa con estructuras de una base de datos relacional**. Puede generar consultas y coordinar cambios, pero no elimina la necesidad de conocer SQL, restricciones y transacciones.

Una **migración** es un cambio versionado del esquema o de los datos. Permite evolucionar una instalación existente siguiendo un orden controlado. [Migraciones de Django](https://docs.djangoproject.com/en/5.2/topics/migrations/).

## 2. Capacidades y papel en una solución

La estrategia de acceso determina cómo se relacionan reglas de aplicación y almacenamiento.

| Opción | Aportación y coste |
|---|---|
| Consultas directas | Control explícito; exige mantener consultas y transformación de resultados. |
| Constructor de consultas | Composición programática sin adoptar necesariamente un modelo completo de objetos. |
| ORM | Reutilización de mapeos y operaciones; puede ocultar costes si no se revisan consultas. |

Estas opciones pueden combinarse con límites claros. Un ORM no garantiza portabilidad completa entre motores, y una consulta directa no implica necesariamente peor diseño.

## 3. Criterios de elección y limitaciones

Los siguientes criterios son recomendaciones del corpus:

- Valorar la frecuencia de operaciones repetitivas y la complejidad de las consultas.
- Comprobar compatibilidad con el motor, sus tipos y el modelo de concurrencia.
- Considerar herramientas del framework si reducen integración y mantenimiento.
- Mantener acceso directo cuando proporcione control necesario y pueda probarse adecuadamente.

Una **sesión de persistencia** coordina operaciones y cambios dentro de una biblioteca. No es una sesión de usuario. Su ciclo de vida debe adaptarse al trabajo realizado. SQLAlchemy, por ejemplo, distingue una sesión por hilo y una sesión asíncrona por tarea. [Sesiones de SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/session_basics.html).

## 4. Estándares, convenciones y herramientas

Las referencias deben cubrir datos, código y evolución:

- Tipos, consultas y transacciones del gestor.
- Convenciones de modelos, nombres y relaciones.
- Bibliotecas de acceso compatibles, como SQLAlchemy o el ORM de Django.
- Migraciones ordenadas y conservadas en control de versiones.
- Política de cambios destructivos y recuperación.

Las herramientas de generación automática de migraciones proponen cambios; no comprenden todas las intenciones del diseño. Renombrados y transformaciones pueden requerir intervención. [Límites de la generación en Alembic](https://alembic.sqlalchemy.org/en/latest/autogenerate.html).

## 5. Buenas prácticas

Estas recomendaciones favorecen consistencia y evolución controlada:

- Definir dónde comienzan y terminan las transacciones.
- Parametrizar valores y validar cualquier parte dinámica de la consulta.
- Revisar consultas generadas y evitar accesos repetidos por cada registro.
- Cerrar conexiones y no compartir sesiones entre trabajos concurrentes sin soporte explícito.
- Revisar migraciones antes de aplicarlas y probarlas sobre datos representativos.
- Separar cambios de esquema y transformaciones complejas cuando facilite controlar fallos.
- Preparar recuperación o avance correctivo; no suponer que todo cambio puede deshacerse sin pérdida.

El **problema N+1** aparece cuando una consulta inicial provoca otra por cada elemento recuperado. Puede requerir ajustar la carga de relaciones, evitando a su vez traer información innecesaria.

## 6. Integración con otras tecnologías

Un **repositorio** es una abstracción que agrupa operaciones de persistencia relevantes para la aplicación. Puede ayudar a separar reglas y almacenamiento si ofrece una frontera útil; no es obligatorio envolver cada llamada del ORM.

Los modelos persistentes y los contratos de API pueden diferir. Debe controlarse qué campos se exponen, cómo se representan tipos y cómo se gestionan errores. Un fallo de almacenamiento no debe comunicarse como una operación satisfactoria.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe concretar estrategia, bibliotecas, versiones, conexiones, transacciones, consultas críticas y migraciones.

También se fijarán pruebas, despliegue de cambios y recuperación. Las fuentes describen mecanismos concretos; los criterios para elegir ORM, consultas o repositorios son recomendaciones del corpus y deben justificarse según la carga y el equipo.
