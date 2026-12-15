# Mesa de Ayuda · Grupo 8 VMS

## Producto
Soporte registra, asigna, responde y resuelve tickets. Operaciones consulta carga y cumplimiento. Ingeniería mantiene una API FastAPI con PostgreSQL, Python 3.12, pytest y Docker Compose. Solo se admite información ficticia en este entorno de práctica.

## Decisiones propuestas para la revisión del grupo
- Adoptar los campos y filtros del spec de referencia de la clase 1. Conservar la prioridad urgente y la comparación exacta del cliente. Eliminar nombre y contacto al cerrar. Nunca imprimir el cuerpo de la solicitud en logs.
- Fechas UTC y plazos de horas corridas. Los valores de ejemplo de la fase 4 quedan sujetos a validación de producto. Una operación sobre un ticket cerrado se rechaza con conflicto.
- Cada escritura se confirma en una transacción. Un ticket inexistente devuelve 404, los datos inválidos 422 y una transición imposible 409. La configuración se recibe del entorno.
- Probar el contrato de la API contra PostgreSQL real y exigir al menos 80 % de cobertura de líneas de app. Medir también aislamiento, concurrencia y persistencia. No se requiere autenticación para la demo local.

## Flujo
Una rama por historia con especificación EARS, plan y tareas antes de implementar. La casilla del backlog registra implementación y verificación local. Registrar aparte revisión humana, CI y merge en el fork. El grupo debe revisar las decisiones antes de integrarlas. El agente no se aprueba a sí mismo.
