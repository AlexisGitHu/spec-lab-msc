# Next.js

| Campo | Información |
|---|---|
| Categoría | Framework web basado en React |
| Ámbitos | Sitios, interfaces y aplicaciones con capacidades de servidor |
| Referencia | Documentación de App Router; fijar Next.js, React y entorno |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

**Next.js es un framework basado en React que integra organización de rutas, renderizado y capacidades de servidor para aplicaciones web**. Esta ficha se refiere a App Router; no deben mezclarse sus convenciones con las de otros sistemas de rutas sin revisar diferencias.

Un **componente de servidor** ejecuta lógica en el servidor según el flujo del framework. Un **componente de cliente** permite interacción y uso de APIs del navegador. La directiva `use client` delimita módulos del cliente, pero no significa que su HTML inicial nunca se genere en el servidor. [Componentes de servidor y cliente](https://nextjs.org/docs/app/getting-started/server-and-client-components).

## 2. Capacidades y papel en una solución

Next.js puede coordinar presentación y operaciones próximas a la interfaz.

| Necesidad | Función posible |
|---|---|
| Navegación | Organizar páginas, rutas y estructuras compartidas. |
| Contenido | Generar representaciones estáticas o dependientes de solicitudes. |
| Interacción | Combinar componentes visuales e interactividad de React. |
| Integración | Consultar datos y servicios desde el servidor o el navegador. |

Puede conectarse a APIs externas o incorporar determinadas operaciones de servidor. Esto no obliga a concentrar entrenamiento, trabajos duraderos o toda la lógica del producto dentro del framework web.

## 3. Criterios de elección y limitaciones

Las siguientes orientaciones son recomendaciones del corpus:

- Considerarlo cuando se utilice React y se necesiten rutas y estrategias de renderizado integradas.
- Valorar generación estática para contenido preparable y ejecución de servidor cuando exista una necesidad real.
- Comparar su complejidad con una interfaz React más sencilla si no se requieren esas capacidades.
- Comprobar que el alojamiento admite las funciones seleccionadas.

La política de caché, actualización y ejecución depende de la versión y de las APIs utilizadas. No debe suponerse que todas las consultas se almacenan o se renuevan automáticamente. Los límites del proveedor de despliegue también condicionan duración, memoria y conexiones.

## 4. Estándares, convenciones y herramientas

Las referencias deben concretar el modelo elegido:

- Reglas de React y convenciones de App Router.
- JavaScript o TypeScript y configuración de análisis.
- Organización de rutas y archivos especiales de Next.js.
- Fronteras entre módulos de servidor y cliente.
- Convenciones de datos, errores, formato y pruebas.

El framework proporciona mecanismos, pero la política de autorización y la estructura del dominio siguen siendo decisiones del proyecto.

## 5. Buenas prácticas

Estas recomendaciones buscan preservar límites y controlar el coste de ejecución:

- Mantener la interactividad en los componentes que realmente la necesitan.
- Evitar enviar secretos y datos internos como propiedades o contenido al navegador.
- Comprobar identidad y permisos en cada operación protegida del servidor.
- Declarar política de caché e invalidación para cada dato importante.
- Separar presentación de reglas y procesamiento prolongado.
- Probar errores de servicios, estados de espera y navegación posterior a la carga inicial.
- Medir el tamaño de recursos y la respuesta de la interfaz.

Ejecutar código en el servidor protege su ubicación, pero no evita filtrar un secreto si se incluye en la salida enviada al cliente.

## 6. Integración y despliegue

La **exportación estática** genera archivos distribuibles sin todas las capacidades de ejecución de servidor. Un despliegue con servidor ofrece otras funciones y requiere operación compatible. [Opciones de despliegue](https://nextjs.org/docs/app/getting-started/deploying).

Next.js puede utilizar bases de datos, proveedores de identidad y servicios de otros lenguajes. Deben comprobarse conexiones, formatos, errores y límites de ejecución. Para trabajos largos conviene definir un mecanismo de inicio, seguimiento y recuperación adecuado, sin asumir que una solicitud web permanecerá activa hasta completarlos.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe justificar Next.js y especificar versión, rutas, modalidad de renderizado, fronteras, datos, caché y alojamiento.

También se definirán identidad, permisos, servicios externos y pruebas. Las fuentes oficiales describen capacidades; los criterios de organización son recomendaciones del corpus que deben responder a los requisitos, sin imponer un proveedor concreto de alojamiento.
