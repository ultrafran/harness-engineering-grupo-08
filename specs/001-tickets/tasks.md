# MDA-1 — Tareas de implementación

Estado: T01–T12 implementadas. Ver comandos, resultados y límites de la validación en [validation.md](validation.md). Referencias: [spec](spec.md) y [plan](plan.md). **CRÍTICA** indica una tarea cuyo fallo bloquea la aceptación por persistencia, integridad, privacidad o validación. Dependencias por ID; A1/A2 del plan fueron confirmados por el equipo el 17/12/2026 y están cubiertos por tests. Cada tarea sigue test → ver fallar → código → volver a ejecutar; no darla por completa solo por escribir el test.

| ID | Tarea | R<n> | Dependencias | Criticidad |
|---|---|---|---|---|
| T01 | Preparar pruebas de API con PostgreSQL real en Compose. | R1–R13; constitución | Ninguna | **CRÍTICA** |
| T02 | Crear esquema persistente y migración inicial. | R1–R3, R6–R7 | T01 | **CRÍTICA** |
| T03 | Crear ticket válido con campos iniciales del servidor. | R1–R2, R6 | T02 | **CRÍTICA** |
| T04 | Rechazar textos ausentes, vacíos y tipos inválidos sin escribir. | R4, R6 | T03 | **CRÍTICA** |
| T05 | Validar prioridad sin coerciones ni normalización. | R1, R5 | T03 | **CRÍTICA** |
| T06 | Persistir creaciones idénticas como tickets distintos. | R2–R3 | T03 | **CRÍTICA** |
| T07 | Consultar por ID y comprobar persistencia entre instancias. | R1, R7–R8 | T03 | **CRÍTICA** |
| T08 | Listar todos con orden estable y sin paginar. | R9 | T03 | Normal |
| T09 | Aplicar filtros individuales/combinados y cliente exacto. | R10–R11 | T08 | Normal |
| T10 | Rechazar filtros inválidos y resolver contrato de query. | R12; R9–R11 | T09 | Normal |
| T11 | Proteger datos en logs y fallos transaccionales. | R1, R4–R5, R13 | T04, T05, T07, T10 | **CRÍTICA** |
| T12 | Integrar aceptación, cobertura y gates en CI. | R1–R13; constitución | T06, T07, T10, T11 | **CRÍTICA** |

## T01 — Entorno de pruebas

- **Test:** preparar fixture HTTP de FastAPI y PostgreSQL real exclusivo para tests; migrar la estructura de `tests/test_tickets.py` sin perder sus casos. Agregar un smoke test que ejecute una consulta real y alcance la aplicación.
- **Ver fallar:** comprobar que el smoke test falla al no existir el servicio/esquema; registrar esto como preparación de infraestructura, no como prueba de un R cumplido.
- **Código:** agregar dependencias, estructura mínima de aplicación, Compose (`api`, `db`, `test`), healthcheck, configuración de conexión y limpieza aislada. Verificar que el smoke test pase y una DB indisponible produzca fallo explícito, sin fallback en memoria.

## T02 — Esquema y transacciones

- **Test:** verificar migración desde base vacía, campos del ticket, valores iniciales y restricción de identificador único sobre PostgreSQL real.
- **Ver fallar:** ejecutar con servicio disponible y esquema ausente o restricción faltante; identificar el fallo concreto.
- **Código:** agregar migración Alembic y modelo SQLAlchemy con UUID único, textos, prioridad, estado, nivel, asignación nullable e instante UTC/secuencia internos. Preparar transacciones por operación; repetir desde una base vacía.

## T03 — Creación válida

- **Test:** `test_r1_crea_y_devuelve_todos_los_campos`, `test_r2_identificador_estado_nivel_y_sin_asignar` y `test_r6_contacto_sin_validar_formato`; comparar respuesta y fila leída desde otra sesión. Tras resolver A1/A2, sumar `test_r6_conserva_texto_original`, `test_r2_campos_del_servidor_en_entrada` y `test_r1_campos_extra`.
- **Ver fallar:** con DB y migración sanas, observar ruta ausente o respuesta/campos incorrectos; guardar fallo de cada comportamiento antes de implementarlo.
- **Código:** implementar entrada/salida y `POST /tickets`, persistir y devolver 201 con todos los campos, estado `abierto`, nivel `1` y `asignado: null`; aceptar contacto de texto libre. Implementar los casos A1/A2 solo tras su aclaración.

## T04 — Textos inválidos

- **Test:** `test_r4_campos_ausentes_o_vacios`, parametrizado sobre los cinco textos y ausencia, cadena vacía y espacios; `test_r4_payload_invalido_no_persiste` para JSON inválido, null, números, listas y objetos. Comprobar cantidad de filas antes/después con sesión independiente.
- **Ver fallar:** demostrar que una entrada inválida se acepta o persiste; una excepción de infraestructura no sirve para este paso.
- **Código:** exigir textos estrictos, validar vacío con `strip()` y traducir errores a 422 sin eco de entrada; no escribir ante rechazo.

## T05 — Prioridad

- **Test:** `test_r1_prioridades_admitidas` con los cuatro valores; `test_r5_prioridad_invalida_no_persiste` y `test_r5_prioridad_ausente_o_no_textual` con ausencia, null, vacío, mayúsculas y otro literal.
- **Ver fallar:** comprobar un rechazo incorrecto de prioridad válida o aceptación/escritura de una inválida.
- **Código:** validar el conjunto exacto antes de persistir y retornar 422 sin filas nuevas para entradas inválidas.

## T06 — Duplicados y concurrencia

- **Test:** `test_r3_mismos_datos_dos_tickets` y `test_r3_creaciones_concurrentes`; lanzar dos peticiones con sesiones independientes y comprobar dos filas, IDs distintos y ambas respuestas válidas.
- **Ver fallar:** evidenciar deduplicación, colisión o pérdida de escritura; si el caso ya pasa por T02/T03, registrar el verde existente sin introducir un fallo artificial.
- **Código:** completar generación de UUID y límites transaccionales solo si los tests detectan una carencia; mantener restricción única y ausencia de deduplicación.

## T07 — Consulta y persistencia

- **Test:** `test_r7_consulta_todos_los_campos`, `test_r7_persistencia_entre_instancias` y `test_r8_id_malformado_e_inexistente`. Crear, cerrar la instancia y consultar desde otra contra la misma DB; comparar todos los campos.
- **Ver fallar:** observar ruta ausente, pérdida del ticket entre instancias, campos omitidos o respuesta incorrecta para inexistente.
- **Código:** implementar `GET /tickets/{id}` con lectura de PostgreSQL, 200 completo o 404 sin detalles internos, incluido ID mal formado.

## T08 — Listado y orden

- **Test:** `test_r9_base_vacia`, `test_r9_lista_todos_sin_paginar` y `test_r9_desempate_estable`; crear varios tickets y fijar instantes iguales mediante fixture en la base para ejercitar el desempate.
- **Ver fallar:** detectar lista incompleta, orden inverso o desempate inestable. No depender de sleeps ni del orden accidental de SQL.
- **Código:** implementar `GET /tickets` como arreglo completo, ordenando por instante y secuencia descendentes; base vacía devuelve `[]`.

## T09 — Filtros y cliente exacto

- **Test:** `test_r10_filtros_combinados` para los siete subconjuntos de estado/prioridad/cliente, con tickets coincidentes y distractores; `test_r10_orden_filtrado`, `test_r10_sin_coincidencias`, `test_r11_cliente_exacto_con_mayusculas` y `test_r11_cliente_vacio`.
- **Ver fallar:** observar filas extra, coincidencias parciales, comparación sin mayúsculas u orden incorrecto. El estado solo admite `abierto` en esta fase: no inventar transiciones para preparar datos.
- **Código:** construir predicados AND y comparación exacta de cliente sin normalización; conservar el orden de T08 y devolver `[]` sin coincidencias.

## T10 — Validación del listado

- **Test:** `test_r12_rechaza_filtros_invalidos`, `test_r12_filtro_vacio` y `test_r10_query_repetida_o_desconocida`; probar cada filtro inválido solo y combinado con filtros válidos.
- **Ver fallar:** demostrar que se ignora un filtro inválido o se devuelve una lista en lugar del rechazo previsto.
- **Código:** validar estado/prioridad antes de consultar, responder 422 y aplicar la convención D6 para query repetida/desconocida. No introducir paginación.

## T11 — Privacidad y errores

- **Test:** `test_r13_logs_sin_nombre_ni_contacto` cubre creación, consulta, listado y validación; `test_r13_error_interno_sin_datos` y `test_r1_fallo_transaccion_sin_filas_parciales` provocan un fallo controlado de persistencia real. Usar marcadores sintéticos únicos y capturar logs de app, servidor y DB; revisar también que los errores HTTP no reproduzcan esos valores.
- **Ver fallar:** identificar el marcador expuesto o el rollback defectuoso. Si la protección ya está presente, documentar el verde sin agregar una fuga artificial.
- **Código:** completar logs por lista de campos permitidos, manejadores de error y rollback; desactivar cuerpos, query strings, SQL echo y parámetros sensibles, incluida la configuración de logs de PostgreSQL usada en Compose.

## T12 — Validación de cierre

- **Test:** configurar ejecución completa en Compose con cobertura mínima 80% sobre aplicación, tests `test_r1_...` a `test_r13_...`, migración desde cero y gates existentes. Verificar que un fallo real de test o cobertura haga fallar CI.
- **Ver fallar:** registrar carencias de integración o cobertura detectadas. Si toda la suite ya pasa, conservar esa evidencia; no bajar umbrales ni fabricar fallos.
- **Código:** ajustar workflow, dependencias y configuración de cobertura para reproducir la validación local; corregir solo problemas que expongan los tests. Registrar los comandos y resultados reales al implementar.
- **Pendiente documental separado:** avisar/corregir la casilla `- []` de MDA-1 antes de confiar en trazabilidad; no alterar el spec ni marcar el backlog como cerrado desde estas tareas de planificación. A1/A2 quedaron resueltas por confirmación del equipo; la aprobación y cierre de fase quedan a cargo del equipo.
