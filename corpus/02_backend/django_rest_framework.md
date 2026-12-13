# Django REST Framework

| Campo | Información |
|---|---|
| Categoría | Framework de APIs sobre Django |
| Ámbitos | Servicios HTTP y acceso estructurado a aplicaciones Django |
| Referencia | Documentación de DRF; fijar compatibilidad con Django y Python |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

**Django REST Framework, o DRF, es una biblioteca para construir APIs web sobre Django**. Es una dependencia adicional, no una capacidad idéntica al núcleo de Django.

Un **serializador** transforma estructuras y objetos en representaciones intercambiables y permite validar datos recibidos. Los serializadores asociados a modelos pueden reducir código repetitivo, pero requieren decidir campos y reglas. [Serializadores de DRF](https://www.django-rest-framework.org/api-guide/serializers/).

Un **ViewSet** agrupa acciones relacionadas; un router puede generar sus rutas. Estas abstracciones facilitan operaciones habituales, sin garantizar que el contrato resultante sea el adecuado. [ViewSets](https://www.django-rest-framework.org/api-guide/viewsets/).

## 2. Capacidades y papel en una solución

DRF puede ofrecer una frontera de acceso a aplicaciones que utilizan Django.

| Necesidad | Función posible |
|---|---|
| Interfaz independiente | Compartir datos y operaciones con un cliente web o móvil. |
| Integración | Exponer funcionalidades a otros servicios. |
| Gestión de información | Crear, consultar y modificar recursos con validación. |
| Procesos de datos o IA | Solicitar trabajos y consultar resultados mediante operaciones definidas. |

La API no tiene por qué reproducir todas las tablas. Debe representar capacidades útiles y controlar qué información se expone. La lógica de entrenamiento o procesamiento permanece en los componentes especializados.

## 3. Criterios de elección y limitaciones

Los criterios siguientes son recomendaciones del corpus:

- Considerarlo cuando se adopte Django y sea necesario un contrato de API.
- Valorar sus abstracciones para reducir repetición sin ocultar reglas relevantes.
- Comparar alternativas si no se necesitan las capacidades de Django.
- Evitar exponer modelos completos únicamente porque las herramientas lo faciliten.

Los permisos de objeto no se aplican automáticamente a cada elemento de un listado. Debe filtrarse la consulta para evitar devolver objetos no autorizados. La creación también requiere comprobaciones específicas. [Limitaciones de permisos de objeto](https://www.django-rest-framework.org/api-guide/permissions/).

## 4. Estándares, convenciones y herramientas

Las referencias deben abarcar lenguaje, framework y contrato:

- HTTP y convenciones REST adoptadas.
- PEP 8 y PEP 257 para Python.
- Convenciones de Django y DRF.
- Esquemas de entrada, salida y errores.
- OpenAPI mediante una solución compatible cuando se requiera documentación del contrato.
- Pruebas de operaciones y permisos.

La autenticación identifica al solicitante; la autorización determina sus acciones permitidas. Configurar la primera no establece automáticamente todas las reglas de la segunda.

## 5. Buenas prácticas

Estas recomendaciones del corpus buscan controlar los datos y las operaciones expuestas:

- Declarar campos de entrada y salida de forma explícita.
- Mantener separadas la validación de formato y las reglas del negocio.
- Establecer una política de permisos explícita, evitando depender de valores predeterminados permisivos.
- Filtrar listados y comprobar acceso a operaciones individuales.
- Evitar consultas repetitivas al serializar relaciones y medir su coste.
- Establecer paginación y límites para respuestas grandes.
- Probar accesos autorizados, denegados y modificaciones de campos protegidos.

Las reglas deben verificarse para todas las acciones, incluidas las personalizadas. El uso de un ViewSet no demuestra que exista autorización suficiente. [Guía de permisos](https://www.django-rest-framework.org/api-guide/permissions/).

## 6. Integración con otras tecnologías

Un **contrato de API** define operaciones, datos y errores compartidos con sus consumidores. DRF puede proporcionar ese contrato a interfaces y servicios de otros lenguajes.

La integración debe concretar identidad, paginación, versiones y comportamiento ante fallos. Los cambios del esquema de base de datos no deben trasladarse automáticamente al contrato público. Las tareas largas requieren decidir cómo iniciarlas, identificarlas y consultar su estado.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar DRF dentro de Django y concretar versiones, recursos, serializadores, acciones, permisos, filtros y documentación.

Se definirán pruebas y compatibilidad con clientes existentes. Las fuentes oficiales respaldan las capacidades; los criterios para elegir abstracciones y organizar reglas son recomendaciones del corpus ajustables al proyecto.
