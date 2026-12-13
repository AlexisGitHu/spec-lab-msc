# Modelado de datos documentales

| Campo | Valor |
|---|---|
| Categoría | Persistencia y modelado |
| Ámbitos | Información semiestructurada, catálogos, aplicaciones y procesos de datos |
| Referencia | Principios de modelado; MongoDB como referencia de implementación |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

El modelado documental es el diseño de estructuras de datos organizadas en documentos con campos, objetos anidados y colecciones. Un documento de base de datos es una estructura de información; no tiene por qué representar un archivo de texto o PDF.

Un esquema flexible permite variaciones entre documentos, pero sigue siendo necesario definir tipos, campos obligatorios, relaciones y reglas de evolución. El modelo debe responder a las operaciones previstas y a las garantías del gestor seleccionado.

## 2. Capacidades y papel en una solución

Este modelado permite representar entidades con atributos variables, agregados de información y estructuras jerárquicas. Es aplicable a catálogos heterogéneos, configuraciones, resultados de experimentos, perfiles o registros de procesos.

La incrustación consiste en guardar información relacionada dentro de un mismo documento. La referencia consiste en almacenar un identificador que permite localizar otro documento. Su elección depende del acceso conjunto, el crecimiento, la reutilización y la frecuencia de actualización. MongoDB desarrolla estos criterios en sus [prácticas de modelado](https://www.mongodb.com/docs/manual/data-modeling/best-practices/).

## 3. Criterios de elección y limitaciones

El diseño documental resulta adecuado cuando las estructuras anidadas reflejan cómo se consulta y modifica la información. No elimina las relaciones: cambia cómo se representan y mantienen.

| Situación | Orientación de diseño |
|---|---|
| Datos pequeños que se leen y cambian conjuntamente | Considerar incrustación |
| Información compartida por muchas entidades | Considerar referencias |
| Listas con crecimiento indefinido | Separar documentos y controlar consultas |
| Copias de datos para acelerar lecturas | Definir actualización y tolerancia a desactualización |

Las relaciones extensas, las restricciones cruzadas y las consultas cambiantes pueden favorecer un diseño relacional. La ausencia de uniones frecuentes no basta para justificar una base documental.

## 4. Estándares, convenciones y herramientas

El contrato de datos debe ser explícito, aunque el gestor admita estructuras heterogéneas. Las referencias habituales son:

- Convenciones consistentes para campos, identificadores y fechas.
- JSON Schema o el sistema de validación del gestor.
- Versionado de esquemas y migraciones documentales.
- Catálogo de índices y consultas representativas.
- Políticas de retención, borrado y tratamiento de campos ausentes.

La implementación concreta puede admitir solo parte de un estándar o introducir diferencias. Debe verificarse el mecanismo de [validación de esquemas de MongoDB](https://www.mongodb.com/docs/manual/core/schema-validation/) u otro gestor seleccionado.

## 5. Buenas prácticas

El diseño debe comenzar por consultas, escrituras y reglas de consistencia, además de la estructura del dominio. Conviene estimar tamaños, cardinalidades y crecimiento; evitar arrays ilimitados; y justificar cada duplicación de información.

La atomicidad es la propiedad por la que una operación se aplica completamente o no se aplica. Su alcance depende del gestor. En MongoDB, las escrituras sobre un documento son atómicas y existen transacciones multidocumento con costes y condiciones específicos; véase la [documentación de transacciones](https://www.mongodb.com/docs/manual/core/transactions/). No se debe generalizar esta capacidad a todas las bases documentales.

## 6. Integración con otras tecnologías

Las aplicaciones pueden validar estructuras mediante bibliotecas y modelos, pero deben coordinar esas reglas con la validación de persistencia. El formato de una API no tiene que coincidir con el documento almacenado: separar ambos contratos facilita cambios y evita exponer campos internos.

## 7. Decisiones para el documento técnico

La propuesta debe identificar documentos principales, campos esenciales, referencias, incrustaciones, índices y consultas. Debe justificar los límites de cada documento y cómo se preservan las reglas entre entidades. Incluirá crecimiento previsto, compatibilidad de versiones, migración, duplicación y requisitos de consistencia, sin asumir que flexibilidad significa ausencia de diseño.
