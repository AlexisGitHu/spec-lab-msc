# Estrategias de renderizado web

| Campo | Información |
|---|---|
| Categoría | Presentación y arquitectura web |
| Ámbitos | Sitios, interfaces y aplicaciones web |
| Referencia | Conceptos generales; implementación dependiente del framework |
| Revisión | 5 de noviembre de 2026 |

## 1. Definición y características

El **renderizado web es el proceso de producir la representación que el navegador muestra al usuario**. La estrategia determina dónde y cuándo se genera el contenido y cómo adquiere interactividad.

El **renderizado en cliente, CSR**, construye contenido mediante código ejecutado en el navegador. El **renderizado en servidor, SSR**, genera HTML en el servidor al atender solicitudes. La **generación estática, SSG**, prepara páginas antes de su consulta, normalmente durante la construcción. [Conceptos de renderizado, web.dev](https://web.dev/articles/rendering-on-the-web).

La **hidratación** conecta lógica interactiva con HTML previamente generado. Mostrar una página y tener todos sus controles operativos no son necesariamente el mismo momento.

## 2. Capacidades y papel en una solución

Las estrategias responden a diferentes necesidades de contenido e interacción.

| Estrategia | Situación que puede favorecerla |
|---|---|
| CSR | Interacción frecuente con información obtenida mediante servicios. |
| SSR | Contenido generado según la solicitud o el usuario. |
| SSG | Información que puede prepararse y distribuirse como archivos. |
| Híbrida | Rutas o componentes con requisitos diferentes. |

Esta tabla es una orientación del corpus, no una regla de selección automática. Angular y otros frameworks permiten combinar modalidades; deben verificarse las capacidades y restricciones de la versión utilizada. [Renderizado híbrido de Angular](https://angular.dev/guide/ssr).

## 3. Criterios de elección y limitaciones

La decisión debe evaluar el recorrido completo y no solo el primer contenido visible:

- Frecuencia de actualización y necesidad de personalización.
- Interacción requerida y cantidad de JavaScript distribuido.
- Dispositivos, redes y navegadores de los usuarios.
- Infraestructura disponible y coste de ejecución.
- Acceso inicial al contenido por personas y herramientas de consulta.

SSR puede añadir trabajo al servidor y seguir necesitando JavaScript en el cliente. SSG requiere un mecanismo para renovar contenido. CSR puede retrasar información si depende de varias descargas. Ninguna modalidad garantiza por sí sola rendimiento, accesibilidad o posicionamiento en buscadores.

## 4. Convenciones y herramientas

Los acuerdos deben hacer explícita la estrategia de cada parte:

- Clasificación de rutas y componentes por modalidad.
- Política de obtención, almacenamiento temporal e invalidación de datos.
- Límites entre código de servidor y navegador.
- Métricas de carga e interacción seleccionadas.
- Pruebas de navegación inicial, navegación posterior y errores.

La **caché** conserva resultados para reutilizarlos. La **invalidación** determina cuándo dejan de ser válidos. Ambas decisiones deben contemplar actualización y privacidad; no basta con activar una opción del framework.

## 5. Buenas prácticas

Estas recomendaciones del corpus permiten comparar alternativas con evidencia:

- Medir rutas representativas con dispositivos y redes adecuados al público previsto.
- Evitar distribuir lógica o datos que solo necesita el servidor.
- Mostrar estados de espera comprensibles y contenido útil cuando sea posible.
- Comprobar coherencia entre HTML inicial e interacción posterior.
- Definir qué datos pueden compartirse en caché y cuáles dependen de identidad.
- Revisar navegación por teclado, foco y mensajes tras cambios dinámicos.
- Evitar convertir toda la aplicación a una única modalidad sin analizar sus partes.

Una carga inicial rápida puede coexistir con interacciones lentas. El análisis debe considerar ambos aspectos y el consumo de recursos.

## 6. Integración con componentes y despliegue

Un **componente de servidor** ejecuta su lógica en el entorno de servidor según el modelo del framework. No debe confundirse esa clasificación con que todo el HTML se genere dinámicamente en cada solicitud.

En Next.js, los componentes de cliente pueden participar en la generación del HTML inicial y después adquirir interactividad en el navegador. La frontera de módulos y la estrategia de generación son decisiones relacionadas, pero diferentes. [Componentes de servidor y cliente](https://nextjs.org/docs/app/getting-started/server-and-client-components).

El despliegue debe soportar las capacidades realmente utilizadas. Una exportación estática no ofrece automáticamente las funciones que requieren ejecución de servidor.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe indicar modalidad por ruta, acceso a datos, caché, personalización, presupuesto de JavaScript y alojamiento.

Se definirán métricas y pruebas para comparar resultados. Las fuentes aportan conceptos y mecanismos concretos; los criterios de selección son recomendaciones del corpus que deben verificarse con la interfaz y carga previstas.
