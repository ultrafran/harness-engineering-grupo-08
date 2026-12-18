# MDA-4 — Evidencia de implementación

Rama `MDA-4-sla-por-prioridad`. Referencias al [spec](spec.md), el [plan](plan.md) y las [tareas](tasks.md).

## Secuencia de pruebas

- **Base.** La primera construcción de la imagen coincidió con la incorporación de T01 y recogió su error de importación. Para aislar MDA-1 se ejecutó `pytest -q --ignore=tests/mda4 --cov=app --cov-fail-under=80 tests` sobre la aplicación original. Pasaron las 102 pruebas con 130/130 sentencias cubiertas.
- **T01.** La primera ejecución de `test_sla.py` falló porque faltaba `app.sla`. Tras incorporar la función de cálculo pasaron sus 12 casos, incluido el cambio de hora en Nueva York.
- **T02.** Antes de ampliar la salida fallaron 12 casos HTTP por las claves ausentes. Los ocho casos de rechazo de campos extra ya pasaban, incluidos los tres intentos de enviar vencimientos. Al agregar las propiedades y los campos de salida pasaron los 33 casos de cálculo, alta y protección seleccionados. Se observó además el fallo de desempate de MDA-1 previsto en T04.
- **T03.** Los ocho casos adicionales de detalle e históricos pasaron en la primera ejecución (32/32 acumulados). Se aplicó la revisión 001 en un esquema aislado, se insertaron dos tickets y se comprobó que la consulta tras `upgrade head` conservó las filas. La revisión 001 sigue siendo la vigente.
- **T04.** La prueba original de desempate guardaba las fechas devueltas al crear y luego cambiaba la creación directamente en la base. Ahora compara con los detalles posteriores a ese cambio en orden inverso de inserción. La prueba adicional de R5 comprueba los IDs independientemente del detalle.

## Evidencia HTTP por criterio

Las rutas siguientes son relativas a [tests/mda4](../../tests/mda4/). Cada caso usa la aplicación con PostgreSQL real del servicio `test-db` y datos sintéticos.

| Criterio | Archivo | Prueba | Casos |
|---|---|---|---:|
| R1 | test_api_sla.py | `test_r1_alta_primera_respuesta` | 4 |
| R2 | test_api_sla.py | `test_r2_alta_resolucion` | 4 |
| R3 | test_api_sla.py | `test_r3_alta_dos_fechas` | 4 |
| R4 | test_api_sla.py | `test_r4_detalle_estable`, `test_r4_detalle_con_plazos_transcurridos` | 6 |
| R5 | test_listado.py | `test_r5_orden_por_creacion` | 1 |
| R6 | test_historicos.py | `test_r6_detalle_cruza_feriado` | 1 |
| R7 | test_historicos.py | `test_r7_ticket_de_revision_001` | 1 |
| R8 | test_listado.py | `test_r8_listado_coincide_con_detalle` | 6 |
| R9 | test_listado.py | `test_r9_utc_en_todas_las_respuestas` | 1 |

## T05 — Validación local

Se ejecutaron los controles de las [tareas](tasks.md#t05--aceptación) con Python 3.12 en la imagen de pruebas y PostgreSQL 17 en un proyecto Compose aislado. La suite específica se repitió sobre el esquema preparado por la suite completa.

| Control | Resultado |
|---|---|
| Ruff | Sin hallazgos |
| Suite completa | 145/145, incluidos los casos de privacidad de la API y Uvicorn |
| Cobertura de la aplicación | 153/153 sentencias (100 %, mínimo 80 %) |
| Suite específica MDA-4 | 40/40, con 28 casos HTTP y 12 de cálculo |
| Pruebas de gates y evals | 14/14 |
| Marcadores de privacidad del workflow | Ninguna coincidencia en 61 líneas de PostgreSQL |
| Trazabilidad y evaluación del spec | R1–R9 presentes en esta fase, spec de MDA-4 con 100/100 |

Gitleaks se ejecuta en el workflow del [PR #3](https://github.com/ultrafran/harness-engineering-grupo-08/pull/3/checks). La fase queda abierta para revisión. Los dos vencimientos se derivan de la política actual. Si esta cambia, habrá que preservar la versión aplicable a los tickets anteriores.
