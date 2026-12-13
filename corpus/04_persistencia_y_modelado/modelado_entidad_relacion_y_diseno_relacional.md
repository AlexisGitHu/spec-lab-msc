# Modelado entidad-relación y diseño relacional

| Campo | Información |
|---|---|
| Categoría | Modelado de datos |
| Ámbitos | Información estructurada y persistencia relacional |
| Referencia | Principios de modelado; restricciones del motor seleccionado |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

El **modelado entidad-relación es una técnica para describir conceptos de un dominio, sus propiedades y sus asociaciones**. Una entidad representa un concepto identificable; un atributo describe una propiedad; una relación expresa una asociación.

La **cardinalidad** indica cuántas instancias pueden participar en una relación. La opcionalidad expresa si esa participación es necesaria. Deben definirse ambas para evitar interpretar un dibujo de forma ambigua.

El **diseño relacional** transforma esas necesidades en tablas, columnas, claves y restricciones. Una clave primaria identifica filas y una clave foránea mantiene referencias entre tablas. [Restricciones en un gestor relacional](https://www.postgresql.org/docs/current/ddl-constraints.html).

## 2. Capacidades y papel en una solución

El modelo permite discutir significado e integridad antes de decidir consultas o interfaces.

| Nivel | Qué define |
|---|---|
| Conceptual | Entidades, propiedades y relaciones del problema. |
| Lógico | Tablas, claves y reglas de representación. |
| Físico | Tipos, índices y decisiones del gestor concreto. |

Puede aplicarse a datos de aplicaciones, procesos, experimentos o resultados. No presupone un sector ni una interfaz web. El modelo debe reflejar reglas reales, no limitarse a copiar pantallas o estructuras de una API.

## 3. Criterios de elección y limitaciones

Las siguientes orientaciones son criterios del corpus:

- Utilizarlo cuando entidades, relaciones y reglas de integridad sean relevantes.
- Ajustar el detalle al tamaño del sistema y a las decisiones que deban tomarse.
- Identificar relaciones muchos-a-muchos que necesiten una tabla de asociación en el diseño relacional.
- Comparar representaciones documentales cuando la estructura y las consultas lo justifiquen.

La **normalización** organiza relaciones para reducir redundancias y anomalías de modificación. No consiste simplemente en dividir tablas: depende de las reglas que relacionan sus atributos. [Introducción a la normalización de Microsoft](https://learn.microsoft.com/en-us/office/troubleshoot/access/database-normalization-description).

La **desnormalización** introduce redundancias deliberadas. Solo debería adoptarse cuando exista una necesidad medida y una estrategia para mantener las copias coherentes.

## 4. Convenciones y herramientas

Las convenciones hacen interpretable el modelo y no deben confundirse con restricciones ejecutables:

- Notación entidad-relación seleccionada y leyenda de símbolos.
- Nombres consistentes para entidades, atributos y asociaciones.
- Diccionario de datos con significado, unidades y valores permitidos.
- Criterios para identificadores, fechas y datos opcionales.
- Versionado del diagrama y del esquema implementado.

Una relación dibujada no garantiza integridad. Debe decidirse qué reglas se expresarán mediante restricciones de la base de datos y cuáles requerirán lógica adicional.

## 5. Buenas prácticas

Estas recomendaciones evitan modelos visualmente claros pero incompletos:

- Definir cada entidad y distinguir datos actuales de históricos.
- Registrar cardinalidad y opcionalidad en ambos extremos de las relaciones.
- Evitar listas de valores concatenados en una columna para representar relaciones.
- Identificar reglas de unicidad además de la clave primaria.
- Definir qué ocurre al borrar o cambiar una referencia.
- Revisar el modelo con operaciones y consultas representativas.
- Mantener correspondencia entre el diseño y las migraciones aplicadas.

Los mecanismos de integridad tienen límites y diferencias entre motores. Algunas reglas entre varias filas necesitan un diseño adicional; no debe suponerse que cualquier condición puede imponerse con una restricción simple. [Restricciones y límites en PostgreSQL](https://www.postgresql.org/docs/current/ddl-constraints.html).

## 6. Integración con otras tecnologías

Un **esquema físico** concreta el modelo en un gestor. Un ORM puede representar parte de ese esquema mediante objetos, pero no sustituye el análisis de relaciones ni garantiza su correcta implementación.

Las APIs y modelos de entrada pueden utilizar estructuras distintas de las tablas. La transformación entre representaciones debe conservar identidad, unidades y reglas. Los índices se eligen según consultas y costes; no son equivalentes a relaciones conceptuales.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe especificar entidades, relaciones, claves, restricciones, historia de cambios y reglas de borrado.

También se documentarán normalización, excepciones y correspondencia con el gestor. El detalle debe permitir implementar y comprobar la integridad. Las fuentes enlazadas ilustran fundamentos y mecanismos; la estructura concreta procede de los requisitos del sistema.
