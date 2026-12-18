# Plan de MDA-1 · Crear y consultar tickets

Implementar POST /tickets, GET /tickets/{id} y GET /tickets con FastAPI y psycopg. Usar UUID público y secuencia interna para orden estable. Inicializar las tablas al arrancar en una base nueva. Mantener los datos al recrear el contenedor de API. Una lista en memoria perdería información al reiniciar. La suite usa otra base aislada de la demo.

## Decisiones y alternativas revisadas

| Criterios | Decisión y motivo |
|---|---|
| R1–R3 | UUID y secuencia separan identidad pública y orden. No exponer el contador interno. |
| R4–R6 | Rechazar entradas inválidas antes de escribir. Descartar normalizar el contacto porque admite texto libre. |
| R7–R8 | Separar UUID inválido (422) de válido ausente (404). Evitar que ambos terminen en el mismo error. |
| R9–R12 | Desempatar por secuencia de alta. Combinar filtros en la consulta y devolver 422 si el cliente está presente pero queda vacío. |
| R13 | Registrar solo el identificador. Excluir el cuerpo completo para no divulgar nombre y contacto. |

## Ajuste de R1 y R11 · 18/12

Usar la misma validación de cliente al crear y buscar. Quitar espacios exteriores, conservar el texto interno y distinguir mayúsculas. Comparar también con el cliente guardado sin espacios exteriores, para encontrar datos anteriores sin reescribirlos. No transformar el nombre, el contacto ni los demás campos.

## Cierre y límites

Ejecutar `docker compose run --build --rm tests python -m pytest -q -p no:cacheprovider tests/test_mda1.py` y luego `docker compose run --build --rm tests`. Revisar el [detalle de pruebas y dependencias](tasks.md). Exigir todos los criterios probados, cobertura de app de al menos 80 %, trazabilidad y eval aprobadas. Ver el alcance excluido en el [spec](spec.md). La revisión del PR corresponde a otra persona.
