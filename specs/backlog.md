# Backlog

Fases en orden de implementación. Una historia por fase. Se revisa entre fase y fase.
La fase en curso es la primera casilla sin marcar.

- [X] [MDA-1](../README.md#historias-cargadas-en-jira) Crear y consultar tickets → [spec](001-tickets/spec.md)
  Integrada en `main` mediante los PR #1 y #2. La [validación](001-tickets/validation.md) registra 102 pruebas aprobadas y 100 % de cobertura de la aplicación.

## Camino a MDA-6

- [ ] [MDA-4](../README.md#historias-cargadas-en-jira) SLA por prioridad: vencimientos de primera respuesta y de resolución → [spec](004-sla-por-prioridad/spec.md)
- [ ] [MDA-5](../README.md#historias-cargadas-en-jira) Escalar de nivel (1, 2 y 3)
- [ ] [MDA-6](../README.md#historias-cargadas-en-jira) SLA vencido: marcar el ticket y escalarlo

MDA-6 depende de MDA-1, MDA-4 y MDA-5. La demostración inicial cubre tickets abiertos
sin respuestas. MDA-4 calcula ambos vencimientos desde la creación según la prioridad.
MDA-5 define cómo subir de nivel.

Para confirmar en el spec de MDA-6, se propone que un ticket dentro del plazo permanezca
sin cambios. Al vencer un SLA, el sistema marca el ticket y lo sube un nivel, con un máximo
de 3. Reevaluar el mismo vencimiento no vuelve a escalarlo.

## Después de MDA-6

- [ ] [MDA-2](../README.md#historias-cargadas-en-jira) Asignar y responder tickets → [spec](https://github.com/ultrafran/harness-engineering-grupo-08/blob/d3910a612d4e1b19997cc636f1cda229ff29c6bc/specs/002-asignar-responder/spec.md)
  Se difiere porque la demostración inicial no requiere asignación ni historial de respuestas.
- [ ] [MDA-3](../README.md#historias-cargadas-en-jira) Cerrar tickets y anonimizar nombre y contacto
  Se difiere porque la demostración inicial solo usa tickets abiertos.
- [ ] MDA-8 — Evaluar el cumplimiento de SLA ante respuestas y cierres
  Historia nueva con identificador tentativo, pendiente de alta en Jira. Se separa de MDA-4
  y MDA-6 la evaluación de la primera respuesta y el cierre frente a sus respectivos plazos.
  Con los eventos de MDA-2 y MDA-3 se podrá determinar el cumplimiento de cada SLA y evitar
  escalamientos indebidos.
- [ ] [MDA-7](../README.md#historias-cargadas-en-jira) Reportes para operaciones: abiertos por nivel y cumplimiento de SLA
  Se difiere hasta contar con datos confiables de escalamiento y cumplimiento de ambos SLA.
