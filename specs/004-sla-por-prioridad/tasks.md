# MDA-4 — Tareas de SLA por prioridad

Estado pendiente de implementación. Ver [spec](spec.md) y [plan](plan.md). Los criterios de esta tabla pertenecen a MDA-4.

| Tarea | Criterios | Depende de |
|---|---|---|
| T01 — Calcular ambos vencimientos | R1, R2, R6 | Ninguna |
| T02 — Devolver y proteger las fechas en el alta | R1, R2, R3, R9 | T01 |
| T03 — Verificar detalle y tickets anteriores | R4, R7, R9 | T02 |
| T04 — Preservar el listado y los filtros | R5, R8, R9 | T03 |
| T05 — Validar regresión y trazabilidad | R1–R9 | T04 |

Antes de T01, ejecutar la suite original y registrar el resultado. En cada tarea agregar la prueba en `tests/mda4/`, ejecutarla antes del cambio, implementar lo mínimo y repetir. Documentar en `validation.md` el fallo observado o el resultado verde inicial si la integración ya resuelve el caso. Separar errores de entorno de fallos de comportamiento.

## T01 — Cálculo en tiempo continuo

- [ ] En `test_sla.py` escribir `test_r1_plazo_primera_respuesta` y `test_r2_plazo_resolucion`. Parametrizar los pares de minutos esperados por prioridad según el spec, sin importar la tabla productiva.
- [ ] Agregar `test_r6_tiempo_continuo`. Cubrir el viernes del ejemplo, un feriado, cambio de año, microsegundos y una zona con cambio de hora. Verificar tiempo transcurrido en UTC. Para prioridad alta, el 31/12/2026 a las 23:30:00.123456 UTC debe dar el 01/01/2027 a las 00:30:00.123456 y 07:30:00.123456 UTC.
- [ ] Implementar la función de `app/sla.py`. Probar que rechace una fecha sin zona y una prioridad desconocida. Verificar que la resolución se mida desde la creación.

## T02 — Alta por HTTP

- [ ] En `test_api_sla.py` dentro de `tests/mda4/` agregar `test_r1_alta_primera_respuesta`, `test_r2_alta_resolucion` y `test_r3_alta_dos_fechas`. Crear un ticket por prioridad mediante `POST /tickets`. Comprobar 201, las claves del plan y las dos diferencias exactas respecto de `creado_en` leído de PostgreSQL tras el commit.
- [ ] Probar cada fecha como campo de entrada y ambas juntas. Exigir 422 sin insertar filas. Extender en `tests/test_api.py` la comparación exacta de claves de MDA-1 manteniendo todas las anteriores.
- [ ] Incorporar las propiedades de `Ticket` y los campos de `TicketOut`. Verificar que el alta funcione con el valor generado en el servidor y que el cliente no pueda sobrescribirlo.

## T03 — Persistencia y fechas anteriores

- [ ] En `tests/mda4/test_api_sla.py`, `test_r4_detalle_estable` compara el alta con dos lecturas por ID desde instancias distintas. Agregar casos con uno y ambos plazos transcurridos mediante fixtures de fecha conocida, sin esperas reales.
- [ ] En `test_historicos.py`, `test_r7_ticket_de_revision_001` crea un esquema aislado en `test-db` siguiendo `tests/test_database.py`. Aplicar 001, insertar tickets sintéticos con fechas conocidas y ejecutar `upgrade head`. Consultar con la aplicación apuntada al mismo esquema. Comparar ambos vencimientos con fechas literales y verificar que los datos originales permanezcan intactos. Liberar el esquema en `finally`.
- [ ] Agregar `test_r6_detalle_cruza_feriado` sobre una fila histórica. Corregir cualquier diferencia en el cálculo común. Evitar escrituras durante la consulta.

## T04 — Listado, filtros y UTC

- [ ] En `tests/mda4/test_listado.py`, `test_r5_orden_por_creacion` usa un ticket urgente anterior a uno de prioridad baja para distinguir el orden descendente de creación del descendente de vencimiento. Incluir otro par donde el más reciente venza primero y dos altas empatadas para comprobar el desempate por secuencia.
- [ ] Adaptar `test_r9_desempate_estable` de MDA-1. Fijar la fecha común antes de leer los detalles esperados y mantener el orden inverso de los IDs de inserción. Comparar las respuestas completas con y sin filtro.
- [ ] En `test_r8_listado_coincide_con_detalle`, comparar por ID ambos vencimientos, el conjunto de resultados y el orden sin filtros, con filtros individuales y combinados, y sin coincidencias.
- [ ] En `test_r9_utc_en_todas_las_respuestas`, comprobar la zona explícita y el desplazamiento cero de los dos campos en alta, detalle y listado antes de normalizar los valores. Incluir un ticket histórico con origen de zona distinta de UTC. Mantener el contrato común y corregir solo las divergencias observadas.

## T05 — Aceptación

- [ ] Ejecutar desde la raíz los comandos siguientes. Repetir la construcción de la imagen después de cambiar archivos. El primer comando de pruebas de aplicación prepara el esquema mediante Alembic y mide la cobertura completa.

```sh
docker compose build test
docker compose run --no-deps --rm test ruff check .
docker compose run --rm test
docker compose run --rm test sh -c "alembic upgrade head && pytest -q tests/mda4"
docker compose run --no-deps --rm test pytest -q gates/tests evals/tests
python gates/trazabilidad.py
python evals/eval_spec.py
git diff --check
```

- [ ] Verificar que R1–R9 tengan pruebas HTTP ejecutadas dentro de MDA-4. Registrar nombres, resultados y cobertura de aplicación ≥80 %. Revisar la regresión de MDA-1, incluidos campos extra, orden, filtros, privacidad y errores.
- [ ] Comprobar en CI los controles de logs de PostgreSQL y secretos. Adjuntar evidencia sintética, registrar cualquier verificación omitida y dejar el cierre de la fase para la revisión del equipo.
