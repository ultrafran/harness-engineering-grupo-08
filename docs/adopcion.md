# Adopción del método · Prueba de concepto

## Cómo se usó el agente

El pedido fue rehacer los ejercicios en el fork nuevo, completar todas las fases y guardar commits locales sin publicar. Para la revisión se pidió contrastar el trabajo con el material del curso, corregir faltantes y mantener la misma restricción. Esta síntesis conserva el objetivo sin publicar conversaciones privadas.

| Origen | Decisión o límite |
|---|---|
| Consigna y referencias del ITBA | Siete historias, trabajo en ramas, datos sintéticos, caso completo y ocho controles. El kit aporta herramientas y la referencia de MDA-1. |
| Decisiones humanas | Trabajar las siete fases y conservar la muestra aparte del desarrollo manual del grupo. Quitar espacios exteriores del cliente en alta y filtro sin alterar mayúsculas ni espacios internos. |
| Propuestas de Codex | Caso integrador MDA-6, plazos de ejemplo, límite inclusivo, un incremento por revisión, cierre sin respuesta como incumplimiento y cálculo de indicadores sobre casos evaluables. |
| Alternativas descartadas durante el desarrollo | Se sustituyó la lista en memoria por persistencia real. Se dejó de buscar pruebas por número global porque R1 de otra fase podía ocultar un faltante. Se conservó R13 aunque la eval de tamaño descuente puntos. |

El contexto técnico se limitó a la consigna, especificaciones, material académico y el sandbox. Las identidades y mensajes del grupo no se incluyen en la entrega. No consta una entrevista formal ni una aprobación de los criterios anterior al código. La revisión actual permite validar o corregir supuestos sin alterar el historial.

## Qué se eliminó de las instrucciones

- Los acuerdos duraderos se consultan en la [constitución](../constitution.md). La regla [de Cursor](../.cursor/rules/grupo08.mdc) apunta a [AGENTS.md](../AGENTS.md).
- El listado de archivos y la fase actual se deducen del repo y del backlog. Se documenta la convención de nombres, sin mantener dos inventarios.
- La exclusión de correos y registros de clase se refuerza con [un hook](../.cursor/hooks/privacidad.py) y casos permitidos y denegados. Las credenciales, permisos efectivos y revisiones humanas requieren controles adicionales.

## Propuesta de adopción para validar

| Momento | Rol propuesto | Acción y evidencia |
|---|---|---|
| Antes de integrar | Producto y soporte | Confirmar plazos, cierre sin respuesta y concurrencia. Registrar cada cambio en spec, plan y test de la fase. |
| Primera revisión del fork | Administrador y revisor independiente | Habilitar Actions, exigir checks y aprobación en main. Conservar PR con prueba por criterio, hallazgos y resolución. |
| Próximo sprint | Desarrollo y QA | Aplicar la [plantilla](plantilla-fase.md) a una historia piloto. Revisar en refinamiento, implementar en rama y contrastar la prueba de aceptación durante la demo. |
| Retrospectiva del piloto | Responsable de herramientas | Comparar fallos reales y falsos positivos de hooks y gates. Priorizar una mejora, asignar responsable y acordar una fecha de seguimiento. |

Quedan fuera de la práctica las credenciales y los sistemas reales. Para adoptar el flujo en otro repositorio, revisar antes los permisos de lectura, la política de datos y las reglas de integración de ese equipo.
