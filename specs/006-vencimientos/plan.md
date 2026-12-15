# Plan de MDA-6 · Detectar y escalar SLA vencidos

Usar una actualización condicional atómica por lote en PostgreSQL. El predicado exige al menos una marca nueva para que la reevaluación concurrente descarte filas ya procesadas. Un proceso periódico en el servicio revisa cada minuto, con opción manual POST /sla/revisar. Para probar el límite se inyecta el instante en la función interna, nunca desde el cliente. Al cerrar se congelan los incumplimientos sin escalar un caso ya resuelto.

## Verificación

Ejecutar tests/test_mda6.py contra PostgreSQL y después la suite completa. Ver [criterios](spec.md) y [tareas](tasks.md).
