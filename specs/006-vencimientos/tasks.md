# Tareas · MDA-6

Desglose para revisión de la implementación local. Cada tarea es crítica para cerrar la fase. Las independientes pueden ejecutarse en paralelo. La aprobación humana queda pendiente.

- [x] **T1 · R1–R3** · Evaluar los dos plazos y la respuesta tardía. Dependencia previa — MDA-2 y MDA-4.
- [x] **T2 · R4–R5** · Procesar simultaneidad, límite y repetición. Dependencia previa — T1 y MDA-5.
- [x] **T3 · R6** · Congelar los resultados al cerrar y verificar el flujo completo. Dependencia previa — T1, T2 y MDA-3.

## Evidencia por criterio

[Pruebas de la historia](../../tests/test_mda6.py) · [Plan](plan.md)

| ID | Pruebas |
|---|---|
| R1 | `test_r1_limite_y_respuesta` |
| R2 | `test_r2_respuesta_tardia` |
| R3 | `test_r3_segundo_plazo` |
| R4 | `test_r4_simultaneos_y_tope` |
| R5 | `test_r5_idempotencia`, `test_r5_flujo_completo_desde_api` |
| R6 | `test_r6_cerrado` |

## Revisión del 18/12

R2 aceptaba una respuesta rechazada y R5 podía pasar con dos revisiones en serie. Ahora se comprueba la fecha de la respuesta aceptada y la espera simultánea de ambos revisores por el mismo ticket. La prueba `test_reloj_reintenta` inicia el reloj desde la API y simula un fallo transitorio. Pasaron las ocho pruebas y tres repeticiones adicionales de R5 en PostgreSQL.
