# Plan de MDA-5 · Escalar de nivel

Bloquear la fila antes de incrementar el nivel. Una restricción adicional en la tabla limita los valores a 1, 2 y 3.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1 | Incrementar en la misma transacción. Aceptar un nivel arbitrario permitiría saltos. |
| R2 | Devolver conflicto en lugar de confirmar un cambio inexistente. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda5.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
