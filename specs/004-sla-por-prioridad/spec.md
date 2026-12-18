# MDA-4 — SLA por prioridad

Historia vinculada a [MDA-4](../../README.md#historias-cargadas-en-jira).

## Contexto

Cada ticket tiene dos plazos de servicio según su prioridad. Ambos empiezan en el
instante de creación del ticket. El primero fija hasta cuándo puede responder
soporte por primera vez y el segundo, hasta cuándo puede resolver el pedido.
El plazo de resolución corre desde la creación aunque todavía no haya respuesta.

### Política de SLA del proyecto

| Prioridad | Primera respuesta | Resolución |
|---|---:|---:|
| `urgente` | 15 min | 4 h |
| `alta` | 1 h | 8 h |
| `media` | 4 h | 72 h |
| `baja` | 24 h | 120 h |

Se cuentan horas corridas (24/7). Por ejemplo, para un ticket de prioridad alta
creado un viernes a las 22:30 UTC, la primera respuesta vence ese viernes a las
23:30 UTC y la resolución vence el sábado a las 06:30 UTC.

La tabla adapta los objetivos de acuse y resolución de
[Insight](https://www.insight.com/en_US/help/xaas-essentials-response-times.html)
al TP. Aquí el primer objetivo corresponde a la primera respuesta de soporte y
el plazo de resolución empieza al crear el ticket. Cada servicio define sus propios
objetivos y [horarios de cobertura](https://www.freshworks.com/helpdesk/sla/).
También se toma como referencia cómo Jira Service Management
[aplica un SLA a tickets existentes](https://support.atlassian.com/jira-service-management-cloud/docs/create-an-sla/)
y [lo muestra en las colas de atención](https://support.atlassian.com/jira-service-management-cloud/docs/set-up-sla-format-display/).

## Historias

Como integrante de soporte, quiero consultar los dos vencimientos de un ticket
para organizar la atención y saber cuánto tiempo queda para resolverlo.

## Criterios

- **R1.** When se crea un ticket con prioridad `baja`, `media`, `alta` o `urgente`, the system shall fijar el vencimiento de primera respuesta aplicando al instante de creación el plazo de primera respuesta de esa prioridad.
- **R2.** When se crea un ticket con una prioridad válida, the system shall fijar el vencimiento de resolución aplicando al mismo instante de creación el plazo de resolución de esa prioridad.
- **R3.** When se devuelve el ticket recién creado, the system shall incluir ambos vencimientos como fechas y horas con zona horaria, identificando cuál corresponde a cada plazo.
- **R4.** When se consulta ese ticket por identificador, the system shall devolver los mismos dos vencimientos informados al crearlo, incluso si uno o ambos ya pasaron.
- **R5.** When se listan tickets con distintos vencimientos, the system shall mantener el orden de creación del más reciente al más antiguo definido en [MDA-1](../001-tickets/spec.md).
- **R6.** When se calculan ambos vencimientos, the system shall sumar los plazos de la tabla en tiempo continuo, incluidos fines de semana y feriados, sin pausas ni redondeos.
- **R7.** Where un ticket existe desde antes de MDA-4, the system shall calcular ambos vencimientos según su prioridad y su instante de creación original, aunque los plazos ya hayan transcurrido.
- **R8.** When se listan tickets con o sin filtros, the system shall incluir para cada ticket los mismos dos vencimientos que en su consulta por identificador.
- **R9.** When se muestran los vencimientos al crear, consultar o listar tickets, the system shall expresar ambos instantes en UTC.

## Fuera de alcance

- Registrar respuestas y cierres (MDA-2 y MDA-3).
- Cambiar de nivel, marcar vencimientos o escalar automáticamente (MDA-5 y MDA-6).
- Evaluar el cumplimiento a partir de respuestas y cierres o generar reportes (MDA-8 tentativa y MDA-7).

## Preguntas abiertas

Ninguna. La política de SLA y los criterios R1 a R9 cubren las cuatro decisiones.
