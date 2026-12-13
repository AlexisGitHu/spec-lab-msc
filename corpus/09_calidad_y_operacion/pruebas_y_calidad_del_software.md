# Pruebas y calidad del software

| Campo | Información |
|---|---|
| Categoría | Verificación y mantenimiento |
| Ámbitos | Aplicaciones, servicios, procesos de datos y sistemas de IA |
| Referencia | Estrategia basada en riesgos; herramientas según tecnología |
| Revisión | 4 de noviembre de 2026 |

## 1. Definición y características

Una **prueba de software es una comprobación del comportamiento de un sistema frente a un resultado o propiedad esperados**. La calidad incluye también aspectos como mantenibilidad, seguridad y adecuación a las necesidades.

Una **regresión** es la pérdida de un comportamiento válido tras introducir cambios. La automatización permite repetir comprobaciones, pero su utilidad depende de que detecten fallos relevantes y tengan expectativas correctas.

Las pruebas no demuestran ausencia absoluta de defectos. Deben proporcionar evidencia suficiente para los riesgos y decisiones del producto, sin confundir cantidad de comprobaciones con calidad.

## 2. Capacidades y papel en una solución

Los niveles de prueba cubren distintas fronteras:

| Tipo | Qué comprueba |
|---|---|
| Unitaria | Una operación pequeña con dependencias controladas. |
| Integración | Colaboración entre componentes, servicios o almacenamiento. |
| Contrato | Compatibilidad de operaciones y datos intercambiados. |
| Extremo a extremo | Un recorrido representativo del sistema completo. |
| Rendimiento o seguridad | Propiedades bajo condiciones y amenazas definidas. |

La selección depende de la solución. Un proceso sin interfaz no necesita pruebas de navegador. Una aplicación con base de datos requiere comprobar aspectos que una simulación de almacenamiento podría no representar.

## 3. Criterios de elección y limitaciones

Estos criterios son recomendaciones del corpus:

- Priorizar reglas críticas, permisos, integridad y fallos que resultarían costosos.
- Utilizar comprobaciones rápidas para operaciones aislables y pruebas de integración para fronteras reales.
- Reservar recorridos completos para comportamientos importantes, evitando repetición innecesaria.
- Medir tiempos y estabilidad de la suite para que pueda utilizarse regularmente.

La **cobertura** mide qué partes del código se ejecutan durante pruebas; no demuestra que las expectativas sean completas. Un **doble de prueba** sustituye una dependencia para controlar su comportamiento. Su uso excesivo puede ocultar incompatibilidades reales.

## 4. Convenciones y herramientas

Las referencias deben ajustarse al lenguaje y a la interfaz:

- Python: unittest o [pytest](https://docs.pytest.org/en/stable/explanation/goodpractices.html).
- Navegador: herramientas como [Playwright](https://playwright.dev/docs/best-practices).
- API: comprobaciones de contrato y operaciones.
- Análisis estático, formato y revisión de código como controles complementarios.
- Datos de prueba, nombres y criterios de aceptación definidos por el equipo.

Una **fixture** prepara datos o recursos de prueba. Debe mantener un estado conocido y limpiar los recursos que crea. Las herramientas no determinan por sí solas qué escenarios son relevantes.

## 5. Buenas prácticas

Estas recomendaciones buscan evidencia estable y útil:

- Relacionar cada comprobación con un requisito, riesgo o defecto conocido.
- Incluir límites, entradas inválidas y dependencias que fallan.
- Evitar que las pruebas dependan de su orden o de datos compartidos modificables.
- Comprobar comportamiento observable, no detalles internos sin valor contractual.
- Controlar tiempo, aleatoriedad y servicios externos cuando sea necesario.
- Evitar esperas arbitrarias en interfaces y utilizar condiciones observables.
- Investigar pruebas intermitentes; repetirlas hasta que pasen no corrige su causa.

Playwright recomienda comprobar resultados visibles e independencia entre pruebas. Estas orientaciones son aplicables a pruebas de navegador, no una obligación de usar esa herramienta. [Buenas prácticas](https://playwright.dev/docs/best-practices).

## 6. Integración con datos y modelos

La **evaluación de un modelo** mide su comportamiento sobre datos y criterios definidos. Complementa las pruebas del programa que lo ejecuta.

Deben separarse datos utilizados para ajustar decisiones y datos reservados para estimar resultados finales. La **fuga de información** aparece cuando información no disponible legítimamente influye en entrenamiento o evaluación. [Errores habituales en scikit-learn](https://scikit-learn.org/stable/common_pitfalls.html).

En generación de texto conviene evaluar criterios y propiedades, no exigir siempre coincidencia literal. Los límites de coste, latencia y calidad deben identificarse por separado y registrarse con versiones y configuración.

## 7. Decisiones para el documento técnico

Una **decisión técnica** debe concretar riesgos, niveles de prueba, herramientas, datos, entornos y criterios de aceptación.

También se establecerán ejecución, responsables y evidencia necesaria para aceptar cambios. Las fuentes describen prácticas de herramientas; la estrategia global es una recomendación del corpus que debe adaptarse al sistema y a sus consecuencias de fallo.
