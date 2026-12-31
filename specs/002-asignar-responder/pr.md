MDA-2 permite asignar y reasignar tickets a una única persona del catálogo y registrar respuestas de cualquier persona existente, incluso sin asignación previa. El detalle devuelve el historial completo, inmutable y cronológico; las escrituras preservan los demás campos del ticket.

Historia: **MDA-2 — Asignar y responder tickets**. [Spec](https://github.com/ultrafran/harness-engineering-grupo-08/blob/MDA-2-asignar-responder/specs/002-asignar-responder/spec.md) · [Plan](https://github.com/ultrafran/harness-engineering-grupo-08/blob/MDA-2-asignar-responder/specs/002-asignar-responder/plan.md) · [Evidencia](https://github.com/ultrafran/harness-engineering-grupo-08/blob/MDA-2-asignar-responder/specs/002-asignar-responder/validation.md).

## Cambios

- `PUT /tickets/{id}/asignacion` asigna o reemplaza la persona actual; quitar la asignación se rechaza.
- `POST /tickets/{id}/respuestas` conserva texto original, autor declarado y fecha del sistema. El detalle incluye todas las respuestas; el listado mantiene su contrato sin historiales.
- Migración incremental 002, catálogo local `usuarios` y seed idempotente de diez usuarios sintéticos (`persona-001` a `persona-010`, dos inactivos). La existencia se verifica sin controlar actividad ni agregar autenticación.
- Locks por ticket, rollback ante fallos de commit y consultas de catálogo sin retener la conexión preliminar. Las lecturas históricas no dependen del catálogo.
- Tests organizados en `tests/mda1` y `tests/mda2`, fixtures comunes y gate de trazabilidad por fase. PostgreSQL de desarrollo se publica solo en localhost:5432 para DBeaver.

## Validación local y cierre

- **186 tests aprobados**, con PostgreSQL real en Compose; **99,23% de cobertura** (258/260 sentencias), por encima del mínimo 80%.
- **17 tests de gates/evals**, lint y evaluaciones de specs aprobados. MDA-2 obtiene 100/100; MDA-1 conserva 80/100 por su tamaño original.
- Verificador de cierre adaptado a Docker, con **10 tests y 4 subtests aprobados**, incluido el filtro que excluye casos de otras fases y omitidos/fallidos del reporte JUnit.
- El verificador ejecutó la suite completa, comprobó R1–R12 aprobados específicamente en MDA-2 y marcó su casilla del backlog. [Salida capturada](https://github.com/ultrafran/harness-engineering-grupo-08/blob/MDA-2-asignar-responder/specs/002-asignar-responder/cierre-verificacion.log).
- El estado de GitHub Actions se revisa en este PR; los resultados anteriores son locales. La apertura del PR y la casilla marcada no sustituyen la revisión ni el merge del equipo.

## Trazabilidad

Los archivos de esta tabla están bajo [`tests/mda2/`](https://github.com/ultrafran/harness-engineering-grupo-08/tree/MDA-2-asignar-responder/tests/mda2). Los nombres agrupan casos parametrizados, y todos fueron aprobados por la suite de cierre.

| Criterio | Comportamiento | Tests principales |
|---|---|---|
| R1 | Asignar, reasignar, repetir el ID y admitir persona inactiva | `test_api.py::test_r1_asignar_y_reasignar` |
| R2 | Rechazar quitar asignación sin modificar datos | `test_api.py::test_r2_rechaza_desasignar` |
| R3 | Rechazar ID ausente/inválido sin alterar ticket ni respuestas | `test_api.py::test_r3_id_invalido_no_modifica`, `test_r3_id_ausente_no_modifica` |
| R4 | Indicar ticket inexistente antes de consultar catálogo | `test_api.py::test_r4_ticket_inexistente_precede_catalogo` |
| R5 | Registrar texto, autor y fecha, con/sin asignación e inactivos | `test_api.py::test_r5_registra_texto_autor_y_fecha` |
| R6 | Rechazar texto ausente, vacío, no textual y entradas inválidas | `test_api.py::test_r6_entrada_invalida_no_modifica`, `test_r6_texto_ausente`, `test_r6_json_invalido` |
| R7 | Consultar detalle completo, aislado por ticket y persistente | `test_api.py::test_r7_detalle_completo_y_persistente`, `test_r7_lectura_independiente_del_catalogo` |
| R8 | Orden cronológico y desempate estable | `test_api.py::test_r8_orden_cronologico_y_desempate` |
| R9 | Impedir editar/borrar respuestas registradas | `test_api.py::test_r9_historial_inmutable` |
| R10 | Conservar duplicados y todas las respuestas concurrentes | `test_api.py::test_r10_respuestas_iguales_se_conservan`, `test_integridad.py::test_r10_respuestas_concurrentes_sin_perdidas` |
| R11 | Tickets nuevos/previos sin asignación ni respuestas | `test_api.py::test_r11_ticket_sin_asignacion_ni_respuestas`, `test_migracion.py::test_r11_migracion_preserva_ticket_001` |
| R12 | Preservar campos e historia, también ante concurrencia/rollback | `test_api.py::test_r12_operaciones_preservan_ticket_e_historia`, `test_integridad.py::test_r12_rollback_commit_real`, `test_r12_responder_y_reasignar_concurrentes` |

## Decisiones y desvíos

- **Catálogo C1:** el equipo resolvió la fuente pendiente al pedir una tabla local y un seed de diez usuarios sintéticos. Se implementó ese adaptador SQL y se probó sobre la fuente real; no queda una integración externa pendiente.
- **Seed:** el driver devolvía `rowcount=-1` aun con inserción correcta. Se corrigió contando los IDs de `RETURNING`; repetirlo no duplica ni sobrescribe usuarios.
- **Pool:** una prueba con una sola conexión reprodujo un 503 incorrecto por retener la lectura del ticket durante la consulta de catálogo. Se separaron lectura preliminar y escritura con lock; el caso ahora pasa.
- **Reintentos de respuestas:** no se deduplican POST válidos; cada uno crea una entrada, conforme R10. Un reintento tras un commit puede duplicar la respuesta.
- **Migraciones:** no se reescribe 001. El downgrade se rechaza si perdería asignaciones, respuestas o usuarios.
- **Verificación por fase:** el verificador original podía contar R homónimos de MDA-1. Ahora filtra los resultados JUnit por la carpeta de la fase, conservando la ejecución de toda la regresión.

## Revisión solicitada

- Comparar el contenido de los tests con cada requisito: la coincidencia del nombre R por sí sola no demuestra cumplimiento.
- Revisar preservación de datos en migración/rollback, serialización por ticket y acceso al catálogo sin agotar el pool.
- Confirmar autor declarado sin autenticación, aceptación de inactivos, seed sin sobrescritura y privacidad en logs/errores.
- Verificar GitHub Actions y destino **`ultrafran/harness-engineering-grupo-08:main`** antes del merge. Este PR se prepara en borrador; el merge lo realiza una persona del equipo.

## Replanning propuesto, sin modificar el backlog

- Mantener MDA-3 como siguiente fase; en su entrevista definir el efecto de cerrar sobre respuestas y reasignaciones, porque ambas operaciones ya existen.
- Mantener MDA-4 y MDA-5 antes de MDA-6, porque el escalamiento por vencimiento depende de SLA y niveles.
- Evaluar dividir MDA-7 en conteos de abiertos y cumplimiento de SLA si supera unos doce criterios: son dos resultados operativos separables. El cambio requiere acuerdo del equipo.
