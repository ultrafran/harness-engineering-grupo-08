# Plan de MDA-6 · Detectar y escalar SLA vencidos

Usar una actualización condicional atómica por lote en PostgreSQL. El predicado exige al menos una marca nueva para que la reevaluación concurrente descarte filas ya procesadas. Un proceso periódico en el servicio revisa cada minuto, con opción manual POST /sla/revisar. Para probar el límite se inyecta el instante en la función interna, nunca desde el cliente. Al cerrar se congelan los incumplimientos sin escalar un caso ya resuelto.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1–R3 | Usar comparación estricta mayor que. Incluir el instante límite en la mora daría falsos incumplimientos. |
| R4–R5 | Actualizar solo si surge al menos una marca nueva. En la prueba de concurrencia retener la fila en una tercera transacción hasta comprobar que ambos revisores esperan en PostgreSQL. Exigir un solo incremento y una sola fila actualizada entre ambos. |
| R6 | Calcular las marcas al cerrar. Delegarlo al proceso periódico perdería los casos resueltos entre revisiones. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda6.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
