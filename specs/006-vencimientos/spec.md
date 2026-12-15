# MDA-6 · Detectar y escalar SLA vencidos

[Historia](../../README.md#historias-cargadas-en-jira) · [Backlog](../backlog.md)

Como supervisora quiero detectar incumplimientos incluso si dos verificadores procesan el mismo caso.

## Criterios

- **R1.** Si todavía no pasó el plazo o se respondió a tiempo, el sistema debe respetar el límite inclusivo sin marcar ese incumplimiento.
- **R2.** Cuando pasa el plazo de primera respuesta sin respuesta o con respuesta tardía, el sistema debe marcar el incumplimiento y escalar el ticket abierto.
- **R3.** Cuando vence la resolución, el sistema debe marcarla y escalar una vez más si corresponde.
- **R4.** Si se detectan dos incumplimientos juntos, el sistema debe guardar ambas marcas y subir un solo nivel por esa revisión, sin superar 3.
- **R5.** Al repetir o ejecutar en paralelo una revisión, el sistema debe procesar una sola vez cada nueva marca.
- **R6.** Si ya está cerrado, el sistema debe conservar el nivel y computar al cierre la falta de respuesta o los plazos incumplidos.

## Fuera de alcance

Alertas externas, reapertura y ajuste de plazos en caliente.

## Preguntas abiertas

Validar las reglas propuestas con el equipo antes de integrar.
