# MDA-2 — Tareas de asignación y respuestas

Estado: T01–T13 implementadas y verificadas localmente. Ver resultados y nombres efectivos de pruebas en [validation.md](validation.md). C1 resuelta: catálogo local `usuarios`, con seed idempotente de diez personas sintéticas autorizado por el equipo. Referencias: [spec](spec.md) y [plan](plan.md).
**CRÍTICA** indica que la tarea bloquea aceptación por catálogo, integridad, preservación de datos,
privacidad o validación. Cada tarea sigue test → ver fallar → código → volver a ejecutar. Cuando
el comportamiento ya funciona, registrar ese verde y no fabricar un defecto. Los R de esta tabla
corresponden a MDA-2, salvo la mención explícita de privacidad heredada de MDA-1.

## Secuencia y dependencias

| ID | Tarea | R<n> | Dependencias | Criticidad |
|---|---|---|---|---|
| T01 | Migrar esquema y preservar tickets de MDA-1. | R1, R5, R7, R11–R12 | Ninguna | **CRÍTICA** |
| T02 | Definir puerto de catálogo y proveedor sintético de aceptación. | R1, R3, R5 | Ninguna | Normal |
| T03 | Conectar y verificar el catálogo existente. | R1, R3, R5 | T01, T02; C1 resuelta | **CRÍTICA** |
| T04 | Asignar y reasignar por ID válido. | R1, R12 | T01, T02 | **CRÍTICA** |
| T05 | Rechazar desasignación, IDs inválidos y ticket inexistente. | R2–R4, R12 | T04, T06 | **CRÍTICA** |
| T06 | Registrar una respuesta válida con autor y fecha del sistema. | R5, R12 | T01, T02 | **CRÍTICA** |
| T07 | Rechazar respuestas inválidas y fallos de catálogo sin escribir. | R3–R6, R12 | T05, T06 | **CRÍTICA** |
| T08 | Consultar asignación e historial persistentes. | R7, R11–R12 | T04, T06 | Normal |
| T09 | Fijar orden cronológico y desempate del historial. | R8 | T08 | Normal |
| T10 | Conservar duplicados y proteger respuestas de edición/borrado. | R9–R10 | T08 | **CRÍTICA** |
| T11 | Verificar concurrencia y rollback de ambas escrituras. | R1, R5, R8, R10, R12 | T05, T07, T09, T10 | **CRÍTICA** |
| T12 | Verificar privacidad en logs y errores de nuevas operaciones. | R3–R6, R12; constitución/R13 de MDA-1 | T07, T08, T11 | **CRÍTICA** |
| T13 | Completar regresión, trazabilidad por fase y validación de CI. | R1–R12 | T03, T11, T12 | **CRÍTICA** |

T03 se verifica contra el catálogo SQL real. Los proveedores sintéticos inyectados complementan esa evidencia sin sustituirla; no hay una URL externa ni datos de producción.

Las fixtures finales de aceptación crean el historial previo mediante la API y verifican snapshots con conexiones independientes. T05 requiere también la operación válida de T06 para esa preparación.
Las pruebas de migración usan un esquema aislado para no interferir con la limpieza de aceptación.

## T01 — Migración incremental

- **Test:** en `tests/mda2/test_migracion.py`, `test_r11_migracion_preserva_ticket_001` crea un ticket bajo revisión 001, migra a 002 y compara todos sus campos; verificar también migración desde cero, inserción de asignación, respuesta con FK válida y rechazo de respuesta huérfana/ID duplicado.
- **Ver fallar:** comprobar que el esquema 001 impide asignar por su check y no tiene respuestas; registrar los fallos de las expectativas del esquema nuevo, diferenciándolos de errores de conexión.
- **Código:** agregar revisión Alembic 002 que quite el check de asignación, cree respuestas con ID, ticket, texto, autor, instante UTC y secuencia y mantenga las demás restricciones. Ajustar modelos y limpieza de fixtures. Definir downgrade seguro: permitirlo solo si no hay asignaciones ni respuestas; rechazarlo explícitamente antes de destruir datos en caso contrario, con su test. No editar revisión 001.

## T02 — Puerto de catálogo

- **Test:** casos de contrato para existencia, ausencia, persona inactiva e indisponibilidad; probar que se usa el ID exacto y que la actividad no condiciona la existencia. Preparar IDs sintéticos diferentes para asignado y autor.
- **Ver fallar:** demostrar la ausencia de la interfaz o una distinción incorrecta entre ausencia e indisponibilidad. La falta inicial de un módulo solo acredita preparación; los casos de contrato deben poder ejecutar antes de considerarlos verificados.
- **Código:** definir puerto de solo lectura y errores tipados; permitir inyección en la aplicación y preparar el proveedor determinista exclusivo de tests. No incluir administración de personas ni usar el proveedor de tests como integración real por defecto.

## T03 — Adaptador SQL y seed del catálogo local

- **Test:** `test_r3_catalogo_postgres_exacto` prueba existencia, ausencia, mayúsculas, espacios y persona inactiva sobre PostgreSQL real. `test_r3_catalogo_sql_indisponible_no_modifica` hace indisponible la tabla real y comprueba 503 sin cambios en ambas operaciones. `test_r1_seed_diez_usuarios_idempotente` y los tests de migración verifican diez IDs estables, inactivos admitidos y ausencia de duplicados o sobrescritura.
- **Ver fallar:** las rutas iniciales estaban ausentes. La primera suite de integración detectó además un conteo incorrecto del seed (`-1` del driver): se corrigió contando los IDs devueltos por INSERT. Las pruebas no presentan un proveedor en memoria como evidencia de la integración real.
- **Código:** tabla `usuarios` creada en revisión 002, `CatalogoPostgres` de solo lectura y seed posterior a la migración, con `ON CONFLICT DO NOTHING`. El adaptador no controla actividad ni requiere otra configuración que `DATABASE_URL`; los errores se sanitizan y las lecturas históricas no consultan el catálogo.
## T04 — Asignación y reasignación

- **Test:** en `tests/mda2/test_api.py`, escribir `test_r1_asignar_y_reasignar`, `test_r1_persona_inactiva`, `test_r1_reasignacion_mismo_id` y `test_r12_asignacion_preserva_campos`; comparar respuesta, fila desde otra conexión e historial previo.
- **Ver fallar:** observar ruta ausente, rechazo por el antiguo check, omisión de asignación en la salida o modificación indebida de otros campos.
- **Código:** implementar entrada estricta y PUT de asignación, consulta de existencia, lock por ticket y actualización solo de `asignado` dentro de una transacción. Devolver 200 después del commit y admitir asignado nullable de texto en los esquemas de salida de creación/listado/detalle.

## T05 — Rechazos de asignación

- **Test:** `test_r2_rechaza_desasignar`, `test_r3_id_invalido_no_modifica`, `test_r3_rechazo_preserva_snapshot`, `test_r4_ticket_inexistente_precede_catalogo` y `test_r4_id_ticket_malformado`; preparar tickets ya asignados y respondidos cuando corresponda. Probar null, ausencia y DELETE además de ID ajeno al catálogo.
- **Ver fallar:** identificar un rechazo incorrecto, una asignación eliminada, escritura residual o una consulta innecesaria al catálogo para ticket inexistente; verificar snapshots completos, no solo cantidad de filas.
- **Código:** validar IDs/entradas antes de escribir, devolver los códigos propuestos y mantener ausencia de desasignación. Resolver ticket antes del catálogo para cuerpos válidos y no exponer valores recibidos en errores.

## T06 — Registro válido de respuesta

- **Test:** en `tests/mda2/test_api.py`, `test_r5_registra_texto_autor_y_fecha`, `test_r5_autor_distinto_o_sin_asignacion` y `test_r12_respuesta_preserva_ticket`; incluir autor inactivo y texto con espacios, saltos y Unicode. Comparar persistencia desde otra conexión y comprobar que el timestamp del sistema cae entre los límites de la solicitud.
- **Ver fallar:** observar operación ausente, pérdida del texto original, rechazo por asignación/actividad o cambios en la asignación y campos protegidos.
- **Código:** agregar esquema de entrada/salida y POST de respuestas, validación de existencia de autor, lock del ticket e inserción con ID, fecha UTC y secuencia del sistema; confirmar antes de devolver 201. La asignación existente no se modifica.

## T07 — Rechazos y catálogo indisponible

- **Test:** `test_r6_entrada_invalida_no_modifica`, `test_r3_catalogo_indisponible_no_modifica` y `test_r4_responder_ticket_inexistente`; parametrizar texto ausente/null/no textual/vacío, autor inválido, JSON inválido, claves extra y metadatos del servidor. Verificar 503 sin escritura para ambas operaciones cuando el proveedor falla.
- **Ver fallar:** demostrar aceptación o modificación indebida, eco de datos en errores o clasificación de indisponibilidad como ID inexistente. Una caída accidental del entorno no sustituye el fallo controlado del proveedor.
- **Código:** completar validación y traducción de errores sin cuerpos ni mensajes crudos del catálogo; rechazar metadatos controlados por el cliente y asegurar ausencia de cambios parciales.

## T08 — Consulta y compatibilidad

- **Test:** en `tests/mda2/test_api.py`, `test_r7_detalle_completo_sin_paginar`, `test_r7_persiste_entre_instancias`, `test_r7_lectura_independiente_del_catalogo`, `test_r11_ticket_sin_asignacion_ni_respuestas` y `test_r12_listado_muestra_asignacion_actual`. Incluir varios tickets para probar que los historiales no se mezclan y un ticket previo a la migración.
- **Ver fallar:** observar detalle incompleto, consulta acoplada al catálogo, historial de otro ticket, paginación o campo de asignación desactualizado en listado. Cerrar el pool inicial y consultar desde una aplicación nueva.
- **Código:** separar resumen y detalle, consultar respuestas solo del ticket pedido y devolver todas sus entradas. Crear/listar conserva su contrato sin agregar historial; detalle sin respuestas devuelve `[]`. Ajustar expectativas extendidas de MDA-1 sin debilitar su creación ni filtros.

## T09 — Orden estable

- **Test:** `test_r8_orden_cronologico` con instantes distintos y `test_r8_desempate_fecha_igual` preparando timestamps iguales en PostgreSQL; repetir consulta para comprobar estabilidad, sin sleeps ni dependencia de IDs UUID.
- **Ver fallar:** detectar orden inverso, accidental o inestable; si ya pasa por la consulta de T08, registrar el verde existente.
- **Código:** ordenar por fecha y secuencia ascendentes; generar ambas dentro del orden de escritura del ticket. No permitir fecha enviada por el cliente.

## T10 — Inmutabilidad y duplicados

- **Test:** `test_r9_historial_inmutable` intenta PATCH/PUT/DELETE sobre una respuesta existente y compara el historial desde otra conexión; `test_r10_respuestas_iguales_se_conservan` registra dos textos y autores idénticos y verifica dos entradas distinguibles.
- **Ver fallar:** detectar una mutación aceptada o deduplicación. Si el método no implementado ya rechaza la operación con 404/405, conservar ese resultado; no agregar una ruta mutable para forzar un rojo.
- **Código:** completar modelo de anexado y restricciones de identidad; no agregar edición/borrado ni claves de idempotencia que contradigan R10. Documentar que reintentar un POST confirmado puede crear otra respuesta.

## T11 — Concurrencia y rollback

- **Test:** `test_r10_respuestas_concurrentes_sin_perdidas`, `test_r12_responder_y_reasignar_concurrentes`, `test_r1_rollback_reasignacion` y `test_r5_rollback_respuesta`. Usar clientes/sesiones separados, barreras, historial previo y fallos diferidos reales al commit; comprobar snapshots, orden y operación posterior exitosa.
- **Ver fallar:** identificar pérdida de respuesta/asignación, cambios de campos protegidos, éxito devuelto antes del commit o residuos tras rollback. No usar sleeps como prueba de concurrencia ni una transacción externa que oculte commits.
- **Código:** completar locks por fila, transacciones cortas y manejo de excepciones/rollback; limitar escrituras a asignación o nueva respuesta según corresponda. La consulta de catálogo ocurre fuera del lock y su resultado se usa para esa operación sin afirmar atomicidad con la fuente externa.

## T12 — Privacidad heredada

- **Test:** `test_r12_privacidad_logs_escrituras` cubre éxito, validación, ID ausente, indisponibilidad de catálogo y error real de DB; incluir marcadores sintéticos de nombre/contacto dentro del texto y en claves extra. Capturar aplicación, Uvicorn real y logs de PostgreSQL; revisar también errores HTTP.
- **Ver fallar:** identificar cualquier marcador expuesto. Si las protecciones existentes de MDA-1 ya lo impiden, registrar el verde y no introducir una fuga artificial.
- **Código:** extender solo donde falten mensajes permitidos y manejo de errores sanitizados; no loguear textos, IDs recibidos arbitrarios, parámetros SQL, cuerpos ni excepciones crudas del catálogo/driver. Conservar configuración de privacidad de Compose.

## T13 — Aceptación y CI

- **Test:** ejecutar `tests/mda2/` y la regresión completa en Compose; comprobar R1–R12 por fase, cobertura de aplicación ≥80%, migración limpia/incremental, lint, eval de spec y tests de gates/evals. Verificar la propagación de salida no cero por test fallido o cobertura insuficiente.
- **Ver fallar:** registrar carencias reales de integración, regresión o cobertura; no reducir umbrales ni contar tests R de otra fase como cobertura de MDA-2. C1 se verifica con el adaptador SQL real y el seed autorizado; la suite con proveedor inyectado no sustituye esa evidencia.
- **Código:** ajustar comandos/fixtures/CI solo cuando la nueva suite lo requiera, mantener ejecución contra PostgreSQL real y sumar los marcadores de privacidad nuevos al chequeo de logs. Documentar evidencia en `validation.md`, incluido el resultado del adaptador real. No cambiar el spec, cerrar la fase ni marcar el backlog desde estas tareas de planificación.
