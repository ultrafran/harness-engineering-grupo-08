# Guía de revisión · Grupo 8

## Orden de integración propuesto

El destino de cada PR es main de [ultrafran/harness-engineering-grupo-08](https://github.com/ultrafran/harness-engineering-grupo-08). Esta guía supone que se conserva la historia de commits al integrar cada rama. No hay PR ni aprobaciones acreditadas en este documento.

**Empezar por grupo08/preparacion.** El commit 494e30b corrige el flujo docente que intentaba ejecutar la suite fuera de PostgreSQL. La preparación ejecuta el kit aun sin aplicación. Cuando aparecen app, tests o fases completadas, el workflow exige pruebas de integración y cobertura en Compose. Las ramas intermedias se crearon antes de ese ajuste. Ejecutar las verificaciones sobre el resultado de combinar cada fase con la base actualizada. Abrir el PR siguiente después de integrar el anterior.

| Orden | Rama | Matriz de criterios y pruebas | Pruebas de API en la simulación |
|---|---|---|---:|
| 1 | grupo08/preparacion | Constitución, backlog, spec 001 y kit | Sin aplicación |
| 2 | MDA-1-tickets-g08 | [Tickets](../specs/001-tickets/tasks.md) | 17 |
| 3 | MDA-2-respuestas-g08 | [Respuestas](../specs/002-respuestas/tasks.md) | 20 |
| 4 | MDA-3-cierre-g08 | [Cierre](../specs/003-cierre/tasks.md) | 23 |
| 5 | MDA-4-sla-g08 | [Plazos](../specs/004-sla/tasks.md) | 28 |
| 6 | MDA-5-niveles-g08 | [Escalamiento](../specs/005-niveles/tasks.md) | 30 |
| 7 | MDA-6-vencimientos-g08 | [Vencimientos](../specs/006-vencimientos/tasks.md) | 37 |
| 8 | MDA-7-reportes-g08 | [Reportes](../specs/007-reportes/tasks.md) | 40 |
| 9 | grupo08/entrega | [Caso SDD](caso-sdd.md) y [checklist](checklist-harness-seguro.md) | 44 |

Las cantidades son acumuladas. Se probaron copias temporales de cada árbol combinado con la preparación y una base nueva por fase. Las matrices enlazadas reflejan la revisión final. Las pruebas adicionales de MDA-1 y MDA-6 del commit a73f57f están incorporadas a la entrega. La rama auxiliar MDA-6-revision-g08 ya está contenida en ella.

El ejercicio de herramientas y gates se distribuyó entre preparación y entrega. No hay un PR independiente de gates. Consultar al equipo docente si exige esa separación. Para revisar las diferencias usar los commits de las fases en el [caso](caso-sdd.md).

## Qué adjuntar a cada PR

1. Historia, enlace a spec, plan y tareas. Copiar la matriz de IDs y tests de la fase pertinente, con los nombres presentes en esa revisión.
2. Resultado de las comprobaciones, hallazgos iniciales y cómo se resolvieron. Revisar el resumen de la eval, el escaneo de secretos, la trazabilidad, los tests y la cobertura. Verificar que no se omitieron pasos.
3. Decisiones humanas y del agente, alternativas descartadas y preguntas pendientes. Registrar un cambio de prioridad o justificar que se mantiene el orden.
4. Identidad del revisor independiente, observaciones, correcciones, aprobación y commit de merge. Conservar enlaces permanentes. Comprobar qué controles son obligatorios en el fork.

## Salida del ejercicio

El responsable del fork verifica el enlace en la planilla, la habilitación de Actions y la protección de main. El equipo confirma las reglas de negocio, valida el hook en el editor y adjunta el PR de MDA-6 y los resultados finales al caso. Para el envío, revisar que el caso y el checklist se puedan abrir desde Drive y que los enlaces referencien el repositorio compartido. No incluir mensajes privados ni datos reales.
