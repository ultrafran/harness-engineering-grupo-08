# MDA-4 — Plan de SLA por prioridad

El [spec](spec.md) define los plazos. Las [tareas](tasks.md) ordenan la implementación y las pruebas de R1 a R9. Esta fase entrega dos fechas de vencimiento. Marcar el ticket y escalarlo corresponde a MDA-6.

## Decisión de cálculo

Usar la prioridad y el instante original `Ticket.creado_en` que ya guarda PostgreSQL. MDA-1 genera ese instante en el servidor y la API no permite modificar estos dos datos. Con la tabla fija del spec, ambos vencimientos son reproducibles incluso para tickets anteriores a MDA-4. No se necesitan columnas, actualización masiva ni revisión Alembic. Se conserva la revisión 001.

1. En `app/sla.py`, definir una única tabla de duraciones por prioridad y una función pura que reciba prioridad y fecha de creación con zona horaria. Devolver dos fechas identificadas por nombre. Una prioridad desconocida o una fecha sin zona indican datos inválidos y no admiten valores por defecto.
2. Convertir el instante original a UTC antes de sumar cada duración por separado con `timedelta`. Conservar los microsegundos. El cálculo es independiente del reloj actual, los horarios locales y los feriados.
3. Exponer los resultados como propiedades de solo lectura de `Ticket` en `app/models.py`, delegando la regla en la función común. Evitar consultas adicionales por ticket. MDA-6 podrá reutilizar el cálculo sin depender de la representación HTTP.

Si en otra fase cambian las duraciones o se permite cambiar prioridades, revisar antes cómo conservar la política aplicable a cada ticket. Sustituir la tabla global sin versionarla cambiaría los vencimientos históricos.

## Contrato y flujo

Ampliar `TicketOut` en `app/schemas.py` con dos campos obligatorios de fecha y hora con zona (`AwareDatetime`). Se serializan en ISO 8601 con desplazamiento UTC (`Z` o `+00:00`).

| Campo de salida | Origen | Criterios |
|---|---|---|
| `vence_primera_respuesta_en` | Creación original más el plazo de primera respuesta | R1, R3, R6, R9 |
| `vence_resolucion_en` | Creación original más el plazo de resolución | R2, R3, R6, R9 |

- **Alta (201).** En `app/tickets.py`, usar el instante generado por PostgreSQL después de `flush()`. Verificar que esté cargado antes de `TicketOut.model_validate(ticket)`. Conservar el retorno posterior al commit. Mantener `TicketIn` con campos extra prohibidos y rechazo 422 si el cliente intenta fijar fechas.
- **Detalle (200).** `GET /tickets/{id}` obtiene las dos fechas por el mismo contrato, incluso para tickets anteriores o con plazos agotados. Mantener 404 para un ID inexistente (R4, R7).
- **Listado (200).** `GET /tickets` ya devuelve una lista de `TicketOut`. Conservar filtros por estado, prioridad y cliente, orden por `creado_en DESC, secuencia DESC` y lista vacía cuando corresponda (R5, R8).
- **Compatibilidad.** Conservar todos los campos previos. Ajustar las pruebas que exigen el conjunto exacto de claves y las que alteran la fecha de creación después del alta. Mantener los controles de privacidad y los errores sanitizados.

## Verificación y entrega

Usar datos sintéticos, HTTP con el cliente existente y PostgreSQL real en `test-db`. Obtener la creación efectiva por ID desde una conexión independiente. Para los casos temporales fijos, insertar fixtures con fecha explícita antes de consultarlos. Comparar contra valores esperados independientes de la función productiva.

La [constitución](../../constitution.md) exige al menos 80 % de cobertura de líneas de aplicación. Ejecutar la regresión completa y documentar por criterio las pruebas realmente ejecutadas en `validation.md` al implementar. La coincidencia de nombres `test_rN_` de otras fases puede dar falsos positivos en el control de trazabilidad. Mantener MDA-4 abierta hasta la revisión y el merge del grupo.
