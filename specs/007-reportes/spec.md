# MDA-7 · Reportes de operaciones

[Historia](../../README.md#historias-cargadas-en-jira) · [Backlog](../backlog.md)

Como responsable de operaciones quiero separar la carga actual del cumplimiento de los dos plazos.

## Criterios

- **R1.** Al consultar la carga, el sistema debe incluir los niveles 1 a 3 con sus tickets abiertos, incluso si el total es cero.
- **R2.** Para cada plazo, el sistema debe separar cumplidos, incumplidos y pendientes y calcular el porcentaje de cumplimiento solo sobre casos evaluables.
- **R3.** Si el plazo ya pasó, el sistema debe computar el incumplimiento aunque la revisión periódica esté pendiente. Un cierre sin respuesta incumple ese indicador.

## Fuera de alcance

Segmentación por cliente, rango temporal o categoría.

## Preguntas abiertas

Validar las reglas propuestas con el equipo antes de integrar.
