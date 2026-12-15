# Tareas · MDA-7

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1** · Contar abiertos en cada nivel. Dependencia previa — MDA-3 y MDA-5.
- [x] **T2 · R2–R3** · Calcular porcentajes y pendientes por plazo. Dependencia previa — T1, MDA-4 y MDA-6.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda7.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_abiertos` |
| R2 | `test_r2_denominadores` |
| R3 | `test_r3_reporte_al_dia` |
