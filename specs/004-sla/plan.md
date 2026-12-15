# Plan de MDA-4 · Plazos de primera respuesta y resolución

Un disparador de inserción fija las dos fechas en PostgreSQL y la migración completa las filas existentes. UTC, horas corridas, sin calendario laboral. Los valores son supuestos del ejercicio. En el instante exacto del límite todavía se cumple.

## Verificación

Ejecutar tests/test_mda4.py contra PostgreSQL y después la suite completa. Ver [criterios](spec.md) y [tareas](tasks.md).
