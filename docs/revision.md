# Qué se revisó en la prueba de concepto

**18/12/2026 · `experimental/mesa-de-ayuda`**. El objetivo es mostrar cómo se trabajaron las siete historias con Codex y qué problemas detectó una segunda revisión. El grupo eligió continuar su implementación a mano. Esta muestra tiene un historial propio desde `25c1046` y se puede ejecutar sin traer otras ramas.

## Casos señalados en las clases 1 a 4

| Riesgo | Qué se comprobó y qué cambió |
|---|---|
| Aceptar una decisión de producto sin discutirla | Se consultó el caso del cliente con espacios. La persona a cargo de la prueba decidió recortar los extremos al crear y filtrar, conservando mayúsculas y espacios internos. Tres pruebas fallaron antes del ajuste. El [spec](../specs/001-tickets/spec.md), el plan y las tareas quedaron registrados en `21ef32f` antes del cambio de código en `61fec45`. Pasaron los 23 casos de la fase. |
| Probar privacidad sin producir ningún log | [R13](../tests/test_mda1.py) exige un mensaje real de alta antes de verificar que nombre y contacto estén ausentes. El rechazo de campos adicionales tampoco los devuelve. Se conserva este criterio a pesar del descuento por tamaño de la fase. |
| Dar por bueno un rechazo por la causa equivocada | En [MDA-2](../tests/test_mda2.py) se prueba texto vacío con responsable ya asignado. En [MDA-3](../tests/test_mda3.py) el ticket cerrado tiene responsable, de modo que el rechazo de una respuesta se debe al cierre. También se conserva el historial. |
| Tener una prueba por nombre sin probar el caso | [MDA-4](../tests/test_mda4.py) comprueba dos asignaciones antes de responder. [MDA-5](../tests/test_mda5.py) prueba el tope y el cierre. [MDA-7](../tests/test_mda7.py) lleva un ticket al nivel 3 y verifica el contador antes y después del cierre. |
| Aceptar una respuesta tardía que nunca se guardó | En [MDA-6](../tests/test_mda6.py) se exige que la respuesta se guarde correctamente y se compara su fecha con el vencimiento. Se prueba el arranque de la tarea periódica desde la API y el reintento ante un fallo de base. |
| Confundir dos ejecuciones en serie con concurrencia | Una tercera transacción retiene la fila. La prueba observa en PostgreSQL las dos escrituras esperando, libera la fila y exige una actualización en total. Tres repeticiones adicionales dieron el mismo resultado. |
| Dejar una fase marcada con tests omitidos | El [control de trazabilidad](../gates/trazabilidad.py) vincula archivo, criterio, aserción y resultado de pytest. En `5846ecd` se cubren cuatro falsos positivos reproducidos antes de la corrección. Una prueba vacía, un nombre dentro de un texto, una omisión o una variante salteada hacen fallar la verificación. Una persona debe revisar la calidad de las aserciones. |
| Depender de instrucciones sin comprobar el bloqueo | El [hook de privacidad](../.cursor/hooks/privacidad.py) permitía transcripciones en Markdown. Dos casos fallaron antes de corregirlo. Los seis casos de privacidad ahora pasan. Queda probar la activación en el editor. |
| Copiar la constitución en las instrucciones o avanzar del spec al código sin revisión | [AGENTS.md](../AGENTS.md) tiene cinco secciones y remite a la constitución. La [guía para iniciar fases](../.agents/skills/iniciar-fase/SKILL.md) pide detenerse para validar el spec y revisar el tamaño antes de planificar. El historial inicial no acredita ese paso para las siete fases. |

## Evidencia reproducible

Ejecutar los [comandos del README](../README.md#verificar-el-proyecto). En la base efímera recién creada pasaron 47 pruebas de aplicación y se ejecutaron los 32 criterios. La cobertura de líneas de `app` fue 100 %. Al repetir sobre el mismo esquema fue 99,26 % porque las migraciones ya se habían aplicado. El umbral es 80 %. El kit aprobó 68 pruebas y 4 subpruebas. La eval dio 80/100 para MDA-1 y 100/100 para las otras seis.

La ejecución usó Docker Compose 5.5.1, Python 3.12.16, PostgreSQL 16.15, FastAPI 0.168.1, Pydantic 2.14.4, psycopg 3.3.10, Uvicorn 0.57.0 y pytest 9.2.0. `pip check` no informó incompatibilidades. Son versiones observadas. Las dependencias admiten rangos y las imágenes usan etiquetas móviles. Starlette 1.10.0 avisó que el uso de httpx 0.29.0 con TestClient está deprecado.

## Límites de la comparación

- Las casillas del [backlog](../specs/backlog.md) indican verificación local. El historial inicial concentra los commits en una identidad, sin una revisión humana por cada fase ni un ciclo de commit por tarea acreditados. Las inspecciones automáticas no cuentan como aprobación del grupo.
- MDA-1 conserva trece criterios de referencia. Para una fase futura se propone separar alta y consulta si el alcance crece. La demo lista todos los tickets según R9 y R10. Para mayor volumen, el tamaño de página y los filtros corresponden a una historia nueva que requiere definición de producto y UX.
- Las reglas de SLA y autoría de respuestas son supuestos de la prueba. Las decisiones de esta rama son independientes de la implementación que el grupo lleva en su rama principal.

## Bandeja web de la demo

La prueba test_r9_bandeja_web inicialmente recibió 404 en la raíz. FastAPI ahora entrega la bandeja y sus recursos desde app/ui. La suite pasó con 48 pruebas y 99,30 % de cobertura de Python. En el navegador se verificaron el listado, el detalle de un urgente y los reportes. Se cargaron ocho ejemplos ficticios por API en cada entorno. Se verificó que la portada pública redirige a /mesa-g08/ y que la bandeja y los reportes funcionan detrás del túnel.
