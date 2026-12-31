# MDA-2 — Asignar y responder tickets

Historia: [MDA-2](../../README.md#historias-cargadas-en-jira).

## Contexto

MDA-1 permite crear y consultar tickets. Esta fase agrega una persona asignada y un historial de
respuestas al ticket, conservando los comportamientos de creación, consulta y listado ya acordados
en el [spec anterior](../001-tickets/spec.md), excepto la ausencia permanente de asignación propia
de aquella fase. Los tickets nuevos continúan creándose abiertos, en nivel 1 y sin asignación.
Se mantienen los acuerdos de la [constitución](../../constitution.md), incluidos datos sintéticos,
ausencia de autenticación y omisión del nombre y contacto de quien reporta en los logs.

Las personas de soporte se identifican mediante su ID en un catálogo existente. Un ID es válido
si existe en ese catálogo; no se exige que la persona figure como activa. La persona de soporte
es distinta de quien reporta el problema, cuyos datos ya forman parte del ticket.

Se permite asignar y reasignar un ticket, pero no quitar su asignación. Cualquier persona del
catálogo puede registrar respuestas, aunque el ticket no esté asignado o esté asignado a otra
persona. El ID del autor se declara al registrar la respuesta; esta fase no verifica la identidad
de quien realiza la solicitud mediante autenticación.

Cada respuesta conserva el texto original, el ID del autor y la fecha/hora de registro generada
por el sistema. El historial no admite edición ni borrado y se ve al consultar el ticket, de la
respuesta más antigua a la más reciente. Asignar o responder no cierra ni escala el ticket.

## Historias

- Como persona de soporte, quiero asignar un ticket a una persona del catálogo para identificar
  quién tiene a cargo su atención.
- Como persona de soporte, quiero reasignar un ticket a otra persona del catálogo para transferir
  su atención sin perder las respuestas registradas.
- Como persona de soporte del catálogo, quiero registrar una respuesta sin depender de la
  asignación del ticket para dejar constancia de lo respondido.
- Como persona de soporte u operaciones, quiero consultar la asignación actual y el historial
  de respuestas de un ticket para conocer quién lo atiende y qué se respondió.

## Criterios

- **R1.** When se solicita asignar o reasignar un ticket existente a un ID de persona que existe en el catálogo, the system shall persistir ese ID como única asignación actual del ticket, sin exigir que la persona figure como activa.
- **R2.** If se solicita quitar la asignación de un ticket, then the system shall rechazar la operación sin modificar el ticket ni sus respuestas.
- **R3.** If una solicitud de asignación o de registro de respuesta omite el ID de persona requerido o indica un ID que no existe en el catálogo, then the system shall rechazar la operación sin modificar el ticket ni sus respuestas.
- **R4.** If se solicita asignar, reasignar o responder un identificador de ticket que no existe, then the system shall indicar su inexistencia sin modificar tickets ni registrar respuestas.
- **R5.** When se solicita registrar en un ticket existente una respuesta cuyo texto no queda vacío después de recortar espacios y cuyo ID de autor existe en el catálogo, the system shall persistir una nueva respuesta con el texto original, ese ID de autor y la fecha/hora de registro generada por el sistema, independientemente de la asignación del ticket y del estado activo del autor.
- **R6.** If falta el texto de una respuesta, no es texto o queda vacío después de recortar espacios, then the system shall rechazar su registro sin modificar el ticket ni sus respuestas.
- **R7.** When se consulta un ticket existente por su identificador, the system shall devolver sus campos, incluida la asignación actual, y todas sus respuestas con texto, ID de autor y fecha/hora de registro, sin paginar el historial.
- **R8.** When se devuelve el historial de respuestas de un ticket, the system shall ordenarlo de la fecha/hora más antigua a la más reciente, manteniendo el orden de registro cuando las fechas/horas coinciden.
- **R9.** If se solicita editar o borrar una respuesta registrada, then the system shall rechazar la modificación sin alterar el historial.
- **R10.** Where se registran dos respuestas válidas con el mismo texto y autor para un ticket, the system shall conservar ambas como entradas distintas del historial.
- **R11.** When se consulta un ticket que nunca recibió una asignación ni respuestas, the system shall devolverlo sin persona asignada y con un historial vacío, tanto si fue creado antes como durante esta fase.
- **R12.** When se asigna, reasigna o responde un ticket, the system shall conservar sin cambios su identificador, cliente, nombre, contacto, categoría, prioridad, descripción, estado y nivel, además de la asignación actual cuando la operación es registrar una respuesta.

## Fuera de alcance

- Crear, editar o eliminar personas del catálogo y controlar si están activas.
- Autenticar a quien realiza la solicitud o verificar que sea la persona indicada como autor.
- Quitar la asignación, mantener un historial de reasignaciones o asignar varias personas a la vez.
- Editar o borrar respuestas, adjuntos, notificaciones y entrega de mensajes a quien reporta.
- Cerrar tickets y anonimizar nombre y contacto (MDA-3).
- SLA, escalamiento de nivel y reportes (MDA-4 a MDA-7).
- Nuevos filtros de listado por persona asignada o autor, e inclusión del historial en el listado
  general de tickets. El listado conserva los filtros y el orden de MDA-1 y muestra la asignación actual.
- Paginación del listado de tickets o del historial de respuestas.

## Preguntas abiertas

Ninguna de comportamiento tras las cinco preguntas de la entrevista. El repositorio no documenta
la fuente ni el contrato de acceso al catálogo existente; esa dependencia debe concretarse en el
plan antes de implementar la validación de IDs, utilizando exclusivamente personas sintéticas.
