---
name: iniciar-fase
description: Preparar el spec de una historia MDA antes de planificar o implementar.
---

Leer constitution.md, AGENTS.md y specs/backlog.md. Identificar la primera historia abierta y sus dependencias. Si no quedan historias abiertas, informar que corresponde revisar el cierre. Comprobar la rama base y la integración de la fase anterior. Si sigue pendiente, informar y frenar. Usar una rama con clave MDA-n sin pisar trabajo de otros.

Entrevistar al equipo sobre los límites y alternativas. Anotar supuestos no confirmados. Escribir specs/NNN-tema/spec.md con criterios observables R1 a Rn, fuera de alcance y preguntas abiertas. Si supera doce criterios, proponer una división sin perder criterios ni renumerar historias existentes. Enlazar el spec en el backlog con casilla abierta.

Ejecutar python evals/eval_spec.py y revisar el resultado. Conservar el spec en un commit local independiente. Mostrarlo y detenerse hasta que una persona apruebe el alcance. El plan y las tareas se elaboran después de esa aprobación y se revisan antes de programar.
