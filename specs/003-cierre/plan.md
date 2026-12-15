# Plan de MDA-3 · Cerrar y anonimizar

Cerrar en una única actualización protegida por bloqueo. Se permite resolver sin respuesta y se conserva esa ausencia para el reporte. El filtro cerrado amplía R12 de MDA-1.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1 | Usar un cambio atómico. Dos operaciones independientes dejarían una ventana con identidad visible. |
| R2–R3 | Mantener los casos cerrados para reportes en lugar de eliminarlos. Un segundo cierre devuelve conflicto para preservar la fecha. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda3.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
