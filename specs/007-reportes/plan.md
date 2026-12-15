# Plan de MDA-7 · Reportes de operaciones

Consultar todos los tickets en una única lectura consistente con agregación de PostgreSQL. Mostrar por separado primera respuesta y resolución. Redondear a dos decimales y devolver porcentaje nulo si no hay evaluables.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1 | Contar cada nivel en la misma lectura para mostrar ceros y evitar cortes de tiempo distintos. |
| R2–R3 | Evaluar a la fecha de consulta. Basarse solo en las marcas dejaría un desfase de hasta una revisión. Con denominador vacío devolver nulo evita informar un incumplimiento ficticio. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda7.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
