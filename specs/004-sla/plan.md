# Plan de MDA-4 · Plazos de primera respuesta y resolución

Un disparador de inserción fija las dos fechas en PostgreSQL y la migración completa las filas existentes. UTC, horas corridas, sin calendario laboral. Los valores son supuestos del ejercicio. En el instante exacto del límite todavía se cumple.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1 | Fijar ambos vencimientos al crear para impedir que un cambio posterior de configuración recalcule el histórico. |
| R2 | Medir desde el alta. Reiniciar el reloj al reasignar alteraría el cumplimiento. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda4.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
