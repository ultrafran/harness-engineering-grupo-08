# Tareas · MDA-5

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1** · Avanzar un nivel y conservar asignación. Dependencia previa — MDA-1 y MDA-2.
- [x] **T2 · R2** · Verificar máximo y bloqueo de cerrados. Dependencia previa — T1 y MDA-3.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda5.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_niveles` |
| R2 | `test_r2_tope_y_cierre` |
