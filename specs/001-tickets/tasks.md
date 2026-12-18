# Tareas · MDA-1

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1–R3** · Definir esquema, identificador propio y alta persistente. Dependencia previa — Ninguna.
- [x] **T2 · R4–R6** · Validar datos y rechazar campos reservados. Dependencia previa — T1.
- [x] **T3 · R7–R8** · Consultar por identificador. Dependencia previa — T1.
- [x] **T4 · R9–R12** · Ordenar y combinar filtros. Dependencia previa — T1.
- [x] **T5 · R13** · Comprobar logs de alta y errores. Dependencia previa — T2.
- [x] **T6 · R1, R11 y R12** · Unificar el recorte de cliente al crear y filtrar. Dependencias — T1 y T4. Antes del cambio fallaron los tres casos de espacios exteriores, incluido el de un ticket ya guardado. Con la validación compartida y el recorte al comparar pasaron los 23 casos en PostgreSQL.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda1.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_persistencia`, `test_r1_cliente_sin_espacios_exteriores` |
| R2 | `test_r2_inicial`, `test_r2_cliente_no_puede_imponer_estado` |
| R3 | `test_r3_repetidos` |
| R4 | `test_r4_obligatorios` |
| R5 | `test_r5_prioridad_invalida` |
| R6 | `test_r6_contacto_libre` |
| R7 | `test_r7_consulta` |
| R8 | `test_r8_ausente`, `test_r8_formato_invalido` |
| R9 | `test_r9_orden`, `test_r9_desempate_por_orden_de_alta` |
| R10 | `test_r10_combinacion` |
| R11 | `test_r11_coincidencia_exacta`, `test_r11_filtro_con_espacios`, `test_r11_cliente_guardado_antes_del_recorte` |
| R12 | `test_r12_filtros_invalidos` |
| R13 | `test_r13_privacidad` |
