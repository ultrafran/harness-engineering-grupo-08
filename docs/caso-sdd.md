# Caso SDD · MDA-6 · Prueba de concepto

**Estado al 18/12/2026.** Caso implementado y probado en `experimental/mesa-de-ayuda` con Codex. El grupo sigue su propio proceso de desarrollo. Esta evidencia describe únicamente la muestra.

## Problema y decisiones

Soporte necesita que un incumplimiento no pase inadvertido. Dos revisores podrían detectar el mismo vencimiento y subir dos niveles por error. La solución conserva una marca por plazo en PostgreSQL y solo modifica una fila si hay alguna marca nueva. La actualización y el escalamiento ocurren en la misma sentencia. Se evita leer la lista en memoria y modificarla después, porque en ese intervalo otro proceso podría adelantar la misma revisión.

La historia está en el [backlog](../specs/backlog.md). El grupo debe validar los supuestos de [la constitución](../constitution.md) y el [origen del trabajo](origen.md). Los acuerdos de plazos son propuestas para la práctica.

| Prioridad | Respuesta | Resolución |
|---|---:|---:|
| baja | 24 h | 72 h |
| media | 8 h | 48 h |
| alta | 4 h | 24 h |
| urgente | 1 h | 4 h |

Los plazos corren desde el alta, incluso en fines de semana. El instante exacto todavía cumple. Una nueva marca sube un nivel, hasta 3. Dos marcas detectadas juntas suben un solo nivel. Un cierre sin respuesta cuenta como incumplimiento de respuesta. Los cierres congelan los resultados y evitan escalamiento posterior.

## De la historia a las pruebas

El commit `232daa5` registra [spec](../specs/006-vencimientos/spec.md), [plan](../specs/006-vencimientos/plan.md) y [tareas](../specs/006-vencimientos/tasks.md). Antes de la implementación, la prueba falló por ausencia del módulo app.sla. El commit `67797ef` agrega [revisión periódica](../app/sla.py), [migración](../app/sql/006.sql), [API](../app/main.py) y [pruebas de integración](../tests/test_mda6.py).

| Criterio | Prueba | Evidencia local |
|---|---|---|
| R1 | test_r1_limite_y_respuesta | Antes y en el límite no se marca. Una respuesta previa detiene el reloj. |
| R2 | test_r2_respuesta_tardia | Una respuesta tardía deja una marca y nivel 2. |
| R3 | test_r3_segundo_plazo | Al vencer el segundo reloj en otra revisión se llega a nivel 3. |
| R4 | test_r4_simultaneos_y_tope | Dos marcas en una revisión dan un solo incremento. Se respeta el máximo. |
| R5 | test_r5_idempotencia | PostgreSQL confirma que ambos revisores esperan por el mismo ticket. Entre ambos actualizan una fila. La repetición actualiza cero. |
| R6 | test_r6_cerrado | Tras cerrar, se conservan los incumplimientos y el nivel. |

El commit `a73f57f` añade `test_r5_flujo_completo_desde_api`. Con una antigüedad simulada de cinco horas y prioridad alta, el caso vence en respuesta, sube a nivel 2 una vez, se asigna, se responde y se cierra dentro del plazo de resolución. El reporte queda con cero tickets abiertos, 0 % de primera respuesta a tiempo y 100 % de resolución a tiempo.

La prueba adicional test_reloj_reintenta comprueba la recuperación tras un fallo temporal de PostgreSQL.

## Demostración reproducible

1. Seguir el [arranque](../README.md) y crear un ticket de prioridad alta. Mostrar los vencimientos a 4 y 24 horas.
2. En la raíz ejecutar `docker compose run --build --rm tests python -m pytest -p no:cacheprovider -v tests/test_mda6.py`. La prueba usa una base aislada y simula el paso del tiempo sin alterar el reloj del equipo. Se esperan ocho pruebas aprobadas en la rama experimental.
3. Mostrar en Swagger la respuesta de POST /sla/revisar y GET /reportes. Un ticket recién creado permanece pendiente. La base de las pruebas es independiente de la aplicación.
4. Ejecutar la suite completa del README y comprobar las verificaciones del [checklist](checklist-harness-seguro.md).

## Evidencia de desarrollo y revisión pendiente

| Fase | Plan | Implementación |
|---|---|---|
| MDA-1 | c72d203 | f4780d7 |
| MDA-2 | cfb0107 | 8234e2d |
| MDA-3 | f5e9e98 | 8f5bdb2 |
| MDA-4 | 03c2612 | 260b078 |
| MDA-5 | 8b26c95 | 48ae9eb |
| MDA-6 | 232daa5 | 67797ef |
| MDA-7 | 3a82243 | 106e295 |

La primera ejecución de MDA-1 reveló que la validación permitía un carácter nulo en campos de texto. La corrección lo rechaza antes de llegar a PostgreSQL. En el cierre se detectó que el verificador de trazabilidad podía contar el criterio de otra historia. Se limitó la búsqueda a tests/test_mdaN.py y se agregó una regresión en `55d4fd8`.

El ensayo de persistencia creó un ticket mediante HTTP, reinició el contenedor de la API y recuperó el mismo identificador mediante el filtro de cliente. También comprobó la anonimización y buscó los marcadores sintéticos de nombre y contacto en los logs de API y PostgreSQL. Sobre PostgreSQL vacío pasaron 47 pruebas de aplicación con 100 % de líneas de app. La suite del kit aprobó 68 pruebas y 4 subpruebas.

## Alcance de la evidencia

Ver [contexto y decisiones](adopcion.md) y [revisión de la muestra](revision.md). El historial original separa plan e implementación por fase. No demuestra una aprobación humana anticipada ni un ciclo de fallo, corrección y commit por cada tarea. Los planes y las matrices de pruebas se ampliaron durante la revisión en `f0a6c0c`. La primera ejecución sin el módulo de SLA acreditó un problema de importación. Para ver un fallo de comportamiento reproducido antes de corregirlo, consultar [T6 de MDA-1](../specs/001-tickets/tasks.md).

El gate de trazabilidad aceptaba casillas mal escritas, historias duplicadas, enlaces equivocados y backlogs vacíos. Cinco pruebas reprodujeron los fallos antes de la corrección. El commit `2a3a7c5` endurece el control. El puntaje de la eval solo indica calidad formal. Es necesario leer los criterios y sus pruebas.

**Para discutir al comparar las soluciones.** Verificar las reglas de cierre y el tratamiento de incumplimientos simultáneos. Si se desea explorar días hábiles o notificaciones externas, definir primero una nueva historia.
