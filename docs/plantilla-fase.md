# Plantilla para una historia

Crear specs/NNN-tema y mantener estos tres archivos vinculados. Usar la clave de la historia en el título del spec y en la rama.

## spec.md

- Historia y enlace al backlog. Persona usuaria, problema y resultado esperado.
- Criterios numerados. Ejemplo de estructura para R1 — Cuando ocurra [evento], el sistema debe [resultado observable].
- Fuera de alcance y preguntas abiertas. Registrar quién validó el comportamiento y cuándo.

## plan.md

| Requisito | Decisión | Motivo | Alternativa descartada | Caso límite y prueba |
|---|---|---|---|---|
| R1 | Completar | Completar | Completar | Completar |

Definir comandos de validación, umbrales y condiciones que impiden el cierre.

## tasks.md

| Tarea | Criterios | Depende de | Crítica | Fallo observado antes del cambio | Test y commit |
|---|---|---|---|---|---|
| T1 | R1 | Completar | Sí o no | Completar | Completar |

El PR debe vincular los tres archivos y las pruebas, indicar qué cambió y qué propuso el agente, incluir resultados y pendientes y registrar la revisión de otra persona. Al terminar, documentar el merge y la próxima decisión del backlog.
