# MDA-4 — SLA por prioridad

Historia vinculada a [MDA-4](../../README.md#historias-cargadas-en-jira).

## Contexto

Cada ticket tiene dos plazos de servicio según su prioridad. Ambos empiezan en el
instante de creación del ticket. El primero fija hasta cuándo puede responder
soporte por primera vez y el segundo, hasta cuándo puede resolver el pedido.
El plazo de resolución corre desde la creación aunque todavía no haya respuesta.

## Historias

Como integrante de soporte, quiero consultar los dos vencimientos de un ticket
para organizar la atención y saber cuánto tiempo queda para resolverlo.

## Criterios

- **R1.** When se crea un ticket con prioridad `baja`, `media`, `alta` o `urgente`, the system shall fijar el vencimiento de primera respuesta aplicando al instante de creación el plazo de primera respuesta de esa prioridad.
- **R2.** When se crea un ticket con una prioridad válida, the system shall fijar el vencimiento de resolución aplicando al mismo instante de creación el plazo de resolución de esa prioridad.
- **R3.** When se devuelve el ticket recién creado, the system shall incluir ambos vencimientos como fechas y horas con zona horaria, identificando cuál corresponde a cada plazo.
- **R4.** When se consulta ese ticket por identificador, the system shall devolver los mismos dos vencimientos informados al crearlo, incluso si uno o ambos ya pasaron.
- **R5.** When se listan tickets con distintos vencimientos, the system shall mantener el orden de creación del más reciente al más antiguo definido en [MDA-1](../001-tickets/spec.md).

## Fuera de alcance

- Registrar respuestas y cierres (MDA-2 y MDA-3).
- Cambiar de nivel, marcar vencimientos o escalar automáticamente (MDA-5 y MDA-6).
- Evaluar el cumplimiento a partir de respuestas y cierres o generar reportes (MDA-8 tentativa y MDA-7).

## Preguntas abiertas

- ¿Qué plazos de primera respuesta y resolución corresponden a cada una de las cuatro prioridades?
- ¿Se cuentan horas corridas o hábiles? Si son hábiles, ¿qué calendario, horarios y zona horaria se aplican?
- ¿Se calculan los vencimientos de tickets anteriores a MDA-4 desde su creación original?
- ¿El listado general también debe mostrar ambos vencimientos?
