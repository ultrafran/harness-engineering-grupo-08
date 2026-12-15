# Plan de MDA-2 · Asignar y responder

Añadir una colección de respuestas en la fila de cada ticket. Bloquear la fila durante las modificaciones para que el autor coincida con la asignación vigente. Mantener el primer instante independiente del historial.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1 | Reemplazar la asignación vigente bajo bloqueo de fila. Leer y escribir en operaciones separadas permitiría una carrera. |
| R2–R3 | Guardar autor en cada respuesta y fijar el primer instante una vez. Consultar solo la asignación actual perdería el autor original. |

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda2.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
