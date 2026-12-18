# Mesa de Ayuda · Acuerdos de la prueba de concepto

## Producto
Soporte registra, asigna, responde y resuelve tickets. Operaciones consulta carga y cumplimiento. Ingeniería mantiene una API FastAPI con PostgreSQL, Python 3.12, pytest y Docker Compose. Solo se admite información ficticia en este entorno de práctica.

## Decisiones propuestas para la revisión del grupo
- Conservar la prioridad urgente. Consultar [MDA-1](specs/001-tickets/spec.md) para los campos y filtros de tickets. Eliminar nombre y contacto al cerrar. Nunca imprimir el cuerpo de la solicitud en logs.
- Fechas UTC y plazos de horas corridas. Los valores de ejemplo de la fase 4 quedan sujetos a validación de producto. Una operación sobre un ticket cerrado se rechaza con conflicto.
- Cada escritura se confirma en una transacción. Un ticket inexistente devuelve 404, los datos inválidos 422 y una transición imposible 409. La configuración se recibe del entorno.
- Probar el contrato de la API contra PostgreSQL real y exigir al menos 80 % de cobertura de líneas de app. Medir también aislamiento, concurrencia y persistencia. No se requiere autenticación para la demo local.

## Flujo
Cada historia parte de una especificación EARS, plan y tareas. La casilla del backlog registra implementación y verificación local. La rama experimental reúne las siete historias como ejemplo independiente. Las propuestas solo pasan al desarrollo del grupo si sus integrantes eligen retomarlas, con revisión humana, CI y PR propios. El agente no se aprueba a sí mismo.
