# Tareas · MDA-3

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1** · Cerrar y borrar nombre y contacto. Dependencia previa — MDA-1.
- [x] **T2 · R2–R3** · Rechazar nuevas operaciones y admitir filtro cerrado. Dependencia previa — T1 y MDA-2.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda3.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_anonimizar` |
| R2 | `test_r2_inmutable` |
| R3 | `test_r3_listado` |
