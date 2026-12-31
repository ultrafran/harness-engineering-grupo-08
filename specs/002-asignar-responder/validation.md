# MDA-2 — Evidencia de implementación

Rama de trabajo: `MDA-2-asignar-responder`. Implementadas T01–T13 con catálogo local PostgreSQL.

## Catálogo y seed autorizados

El pedido de implementación resolvió C1 con la tabla `usuarios` y un seed de diez personas
sintéticas. IDs: `persona-001` a `persona-010`; nombres `Usuario Sintético 01` a `10`, contactos
`usuario01@example.test` a `usuario10@example.test`. Las ocho primeras figuran activas y las dos
últimas inactivas; la actividad no restringe asignaciones ni respuestas.

La migración 002 crea el catálogo y las respuestas, y retira el check que obligaba a dejar
`asignado` nulo, conservando la revisión 001 publicada y los datos existentes. El seed corre
separadamente después de migrar y antes de la API/tests, usa `ON CONFLICT DO NOTHING` y cuenta
los IDs devueltos por PostgreSQL. No sobreescribe personas existentes. Una consulta directa de
verificación devolvió **10 usuarios, 2 inactivos**. Las pruebas repiten el seed y verifican que
no duplica ni sobrescribe un usuario modificado.

El adaptador de catálogo consulta la tabla real por ID exacto. Sus errores operativos se
traducen a 503 sin escrituras; un ID ausente produce 422. Los proveedores inyectados solo se
usan para escenarios controlados y no sustituyen la evidencia del adaptador SQL.

## Resultados finales

| Verificación local | Resultado |
|---|---|
| Suite de aplicación completa en Compose/PostgreSQL | 186 tests aprobados, sin advertencias |
| Tests propios de MDA-2 | 84 casos dentro de la suite completa |
| Regresión de MDA-1 | 102 casos, con detalle extendido e integración de runtime adaptados a MDA-2 |
| Cobertura de aplicación | 99,23%: 258/260 sentencias; umbral exigido 80% |
| Ruff | Sin hallazgos |
| Tests de gates/evals | 17 aprobados |
| Eval de MDA-2 | 100/100 |
| Eval de MDA-1, sin modificarlo | 80/100 por sus 13 criterios; supera el umbral 70 |
| Trazabilidad MDA-2 | R1–R12 presentes exclusivamente en `tests/mda2` |
| Logs de PostgreSQL | Sin marcadores personales de tests ni contactos del seed |
| Cobertura insuficiente, control negativo | Un único test con umbral 100% da 69,23% y devuelve código 1, como se esperaba |

Las dos sentencias no cubiertas son la salida de módulo del CLI del seed y la defensa ante un
ticket eliminado entre la comprobación preliminar y el lock. No se inventaron fallos para obtener
100% de líneas. El control negativo de cobertura se ejecutó aparte; no cambia el 99,23% de la
suite completa. El gate de fase tiene pruebas que demuestran que un R de otra carpeta no puede
satisfacer el requisito local.

## Test → fallo → corrección

1. Se escribieron tests de nuevas operaciones y migración antes de implementarlas. Una ejecución
   focalizada produjo **7 fallos esperados**: rutas ausentes, historial no devuelto y tabla de
   respuestas inexistente. Los tests accedían a PostgreSQL real, con la revisión 001 aplicada.
2. La primera integración completa produjo **181 aprobados y 1 fallo**: el seed insertaba bien los
   usuarios pero informaba `-1` al usar `rowcount` del driver. Se cambió a contar IDs de `RETURNING`;
   las pruebas de idempotencia y preservación pasaron después.
3. Se ampliaron migración, CLI y runtime: **185 tests aprobados**, incluyendo downgrade sin borrado,
   rechazo de respuestas huérfanas/IDs duplicados y privacidad de escrituras reales de Uvicorn.
4. En la revisión de concurrencia se agregó un pool de una sola conexión. La prueba reprodujo un
   **503 incorrecto** porque se retenía la conexión del ticket al consultar el catálogo. Se separó
   la lectura preliminar y se liberó su conexión antes de la consulta de existencia; el test pasó.
   La escritura posterior toma el lock y vuelve a comprobar el ticket en su propia transacción.
5. Se ejecutó nuevamente la suite final de **186 casos** con cobertura y los gates. Las protecciones
   existentes que ya rechazaban edición/borrado se conservaron; no se introdujeron defectos para
   fabricar un ciclo rojo adicional.

## Evidencia por requisito y tarea

Los nombres de pruebas propuestos en el plan se consolidaron en estos casos parametrizados;
esta tabla identifica los nombres efectivos, además de las referencias conservadas en las tareas.

| R<n> | Casos principales en `tests/mda2/` | Tareas |
|---|---|---|
| R1 | `test_r1_asignar_y_reasignar`, `test_r1_seed_diez_usuarios_idempotente`; incluye mismo ID e inactivo | T01–T04, T11 |
| R2 | `test_r2_rechaza_desasignar` y snapshots después de null/DELETE | T05 |
| R3 | `test_r3_id_invalido_no_modifica`, `test_r3_id_ausente_no_modifica`, `test_r3_catalogo_sql_indisponible_no_modifica`, `test_r3_catalogo_postgres_exacto` | T02–T03, T05, T07 |
| R4 | `test_r4_ticket_inexistente_precede_catalogo`, parametrizado por operación e ID | T05, T07 |
| R5 | `test_r5_registra_texto_autor_y_fecha`, `test_r5_respuesta_no_huerfana_e_identidad_unica` | T01, T06–T07 |
| R6 | `test_r6_entrada_invalida_no_modifica`, `test_r6_texto_ausente`, `test_r6_campos_extra`, `test_r6_json_invalido` | T07 |
| R7 | `test_r7_detalle_completo_y_persistente`, `test_r7_lectura_independiente_del_catalogo` | T08 |
| R8 | `test_r8_orden_cronologico_y_desempate`, más escrituras concurrentes | T09, T11 |
| R9 | `test_r9_historial_inmutable`, con métodos y snapshots de DB | T10 |
| R10 | `test_r10_respuestas_iguales_se_conservan`, `test_r10_respuestas_concurrentes_sin_perdidas` | T10–T11 |
| R11 | `test_r11_ticket_sin_asignacion_ni_respuestas`, `test_r11_migracion_preserva_ticket_001`, `test_r11_downgrade_no_borra_usuarios` | T01, T08 |
| R12 | `test_r12_operaciones_preservan_ticket_e_historia`, `test_r12_rollback_commit_real`, `test_r12_responder_y_reasignar_concurrentes`, `test_r12_catalogo_no_necesita_dos_conexiones`, `test_r12_privacidad_logs_escrituras` | T04–T12 |

La privacidad de la constitución y R13 de MDA-1 se verifica también con Uvicorn en proceso
separado y logs reales de PostgreSQL. T13 integra los comandos y el gate de fase en CI.
Las respuestas concurrentes usan clientes independientes, barreras y locks de fila; los fallos
de commit son errores diferidos reales de PostgreSQL y sus snapshots se leen con otra conexión.
El detalle se comprueba con más de cien respuestas, tickets diferentes y una instancia nueva.
Las migraciones se prueban en esquemas aislados, desde cero y con datos bajo la revisión 001.

## Reproducir

```bash
docker compose run --build --rm test
docker compose run --no-deps --rm test ruff check .
docker compose run --no-deps --rm test python evals/eval_spec.py
docker compose run --no-deps --rm test python gates/trazabilidad.py
docker compose run --no-deps --rm test python -m gates.trazabilidad_fase specs/002-asignar-responder/spec.md tests/mda2
docker compose run --no-deps --rm test pytest -q gates/tests evals/tests
```

Para iniciar la API, usar `docker compose up --build -d api`; la migración y el seed se ejecutan
automáticamente. Las instrucciones y ejemplos están en el [README](../../README.md#ejecutar-mda-2).

## Alcance de esta evidencia

Los comandos se ejecutaron localmente dentro de Docker. El workflow está actualizado, pero no
se publicó ni ejecutó GitHub Actions desde esta tarea. El job de secretos de la historia permanece
sin cambios y no se presenta como ejecutado localmente. El spec, la constitución y la revisión 001
quedaron intactos durante la implementación. El cierre posterior del backlog se documenta a continuación. No quedan
preguntas funcionales ni una fuente de catálogo externa pendiente.

## Cierre verificado

El skill `cerrar-fase` ejecutó `.cursor/skills/cerrar-fase/verificar_cierre.py` usando el entorno
local `.venv/cierre` para Python y Compose para la suite. El verificador corrió **186 tests**, con
**99,23% de cobertura**, analizó el reporte JUnit exclusivamente para MDA-2 y confirmó tests
aprobados de **R1–R12** antes de marcar `[x]` en el backlog. Su adaptación pasó **10 tests y
4 subtests**; el lint del verificador y sus tests también pasó.

La [salida capturada](cierre-verificacion.log) conserva el resultado del comando. La
[descripción del PR](pr.md) contiene la trazabilidad, decisiones y puntos de revisión. La fase
queda pendiente del merge del equipo; no se aplicó ningún replanning al backlog.
