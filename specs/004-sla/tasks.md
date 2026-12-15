# Tareas · MDA-4

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1** · Migrar y probar los cuatro pares de plazos. Dependencia previa — MDA-1.
- [x] **T2 · R2** · Comprobar que los cambios conservan los plazos. Dependencia previa — T1 y MDA-2.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda4.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_vencimientos` |
| R2 | `test_r2_estables` |
