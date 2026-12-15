# MDA-1 — Plan de creación y consulta de tickets

## Enfoque

Implementar una API FastAPI con validación de entrada, una capa pequeña de operaciones de tickets y persistencia transaccional en PostgreSQL mediante SQLAlchemy y migraciones Alembic, ejecutada con Docker Compose. Crear primero tests pytest de comportamiento que accedan por HTTP a la aplicación conectada a PostgreSQL real; implementar después cada comportamiento de R1–R13 y verificar tanto respuestas como efectos persistidos. Mantener separados los modelos de entrada, salida y almacenamiento para proteger los campos generados por el servidor y los datos que llegan a los logs. Los únicos comportamientos de negocio exigidos son los del [spec](spec.md); las decisiones técnicas de este documento son valores por defecto revisables.

## Punto de partida

- Rama existente y activa: `MDA-1-tickets`; se reutiliza, sin recrearla ni perder su historia.
- No hay aplicación ni configuración de Compose en el árbol actual. `tests/test_tickets.py` importa `app.tickets.Mesa`, cubre parcialmente R1–R12 y no verifica API ni PostgreSQL. Migrar esos casos a pruebas de API y ampliar su alcance; no crear una API interna `Mesa` solo para satisfacer ese archivo.
- La constitución exige PostgreSQL real en Compose, cobertura de aplicación ≥80%, exclusión de tests y migraciones de esa medida y ausencia de nombre/contacto en logs.
- El CI actual instala pytest y ejecuta tests en el host; habrá que integrar la ejecución con Compose para que verifique los acuerdos de la constitución.

## Decisiones por defecto

| Decisión | Por qué | Alternativa descartada | R<n> |
|---|---|---|---|
| `POST /tickets`, `GET /tickets/{id}` y `GET /tickets`; JSON de entrada y salida, listado como arreglo. | Contrato pequeño que representa las tres operaciones. | Rutas de acciones y envoltorios sin necesidad actual. | R1, R7–R10 |
| Crear devuelve 201; consultar/listar, 200; inexistente, 404; entrada inválida, 422. Error con `detail` y códigos de causa, sin valores recibidos. | Respuestas consistentes y verificables que no reflejan datos sensibles. | Errores con 200 y reproducción automática del cuerpo inválido. | R1, R4–R5, R7–R8, R12–R13 |
| Campos públicos: `id`, `cliente`, `nombre`, `contacto`, `categoria`, `prioridad`, `descripcion`, `estado`, `nivel`, `asignado`. | Representa todos los campos del spec, con `asignado: null`. | Exponer nombres y metadatos internos del almacenamiento. | R1–R2, R7 |
| UUID v4 con restricción única como identificador público. | Identificador opaco sin significado de negocio. | Identificador público numérico correlativo. | R2–R3 |
| SQLAlchemy y Alembic; una transacción por creación y lectura posterior desde otra sesión. | Persistencia verificable y esquema reproducible desde una base vacía. | Diccionario en memoria y creación informal del esquema al arrancar. | R1, R3–R7 |
| Los siete campos de entrada son obligatorios y de tipo texto estricto; prioridad admite solo los cuatro valores literales. | Evita coerciones silenciosas y aplica el conjunto permitido. | Convertir números o estructuras a texto, o normalizar mayúsculas de prioridad. | R1, R4–R6 |
| Validar vacíos con `strip()` sin modificar el texto almacenado, sujeto a A1. | Distingue la comprobación de vacío de la conservación de texto. | Recortar automáticamente todos los valores persistidos. | R1, R4, R6, R11 |
| Guardar instante UTC de creación y secuencia interna de desempate; ordenar por ambos descendentes. | Orden estable incluso con timestamps iguales, sin exponer el desempate. | Orden por UUID o por la posición accidental de las filas. | R9–R10 |
| Filtros opcionales combinados con AND; cliente por igualdad exacta sensible a mayúsculas, sin `strip()` ni búsqueda parcial. | Implementa el filtro exacto y conserva el significado de los valores recibidos. | `ILIKE`, búsqueda por prefijo o combinación con OR. | R10–R12 |
| Validación antes de escribir, restricciones en la base y rollback ante fallo. | Rechazos sin tickets residuales y unicidad aun con concurrencia. | Escrituras parciales y validación solo tras persistir. | R2–R5 |
| Logs con operación, resultado e identificador; no registrar cuerpos, query strings ni parámetros SQL. Desactivar SQL echo. | Previene exposición en aplicación, servidor y errores. | Registrar cada solicitud completa y redactar luego. | R13 |
| Compose con servicios `api`, `db` y `test`, healthcheck de DB y base de pruebas aislada. | Pruebas repetibles sin afectar datos de desarrollo. | SQLite o mocks como evidencia de aceptación. | R1–R13; constitución |

## Casos que el spec no detalla

Los casos D son convenciones técnicas propuestas; cada uno tiene una prueba. Los A requieren aclaración de producto antes de cerrar su tarea dependiente.

| Caso | Tratamiento propuesto | Test previsto | Trazabilidad |
|---|---|---|---|
| D1. JSON mal formado, `null` o tipos distintos de texto. | 422, error sin eco de entrada y ninguna inserción. | `test_r4_payload_invalido_no_persiste`, parametrizado por campo y tipo; `test_r5_prioridad_ausente_o_no_textual`. | R4–R6, R13 |
| D2. UUID con formato inválido. | 404 sin consulta fallida ni detalle interno; mismo contrato que UUID válido inexistente. | `test_r8_id_malformado_e_inexistente`. | R8 |
| D3. Base vacía o filtros sin coincidencias. | 200 con `[]`. | `test_r9_base_vacia` y `test_r10_sin_coincidencias`. | R9–R10 |
| D4. Empate de instante de creación. | Desempatar por secuencia interna descendente; usar fixture con igual instante, sin sleeps. | `test_r9_desempate_estable`, también con filtros en `test_r10_orden_filtrado`. | R9–R10 |
| D5. Filtro presente con valor vacío. | Estado/prioridad vacíos: 422; cliente vacío: comparación exacta, sin coincidencias. | `test_r12_filtro_vacio` y `test_r11_cliente_vacio`. | R10–R12 |
| D6. Parámetros de query repetidos o desconocidos. | 422 para evitar interpretación silenciosa; no agregar paginación. | `test_r10_query_repetida_o_desconocida`. | R9–R12 |
| D7. Error de persistencia. | Rollback, respuesta 500 genérica y logs sin cuerpo ni parámetros. | `test_r1_fallo_transaccion_sin_filas_parciales` con fallo controlado sobre conexión real y `test_r13_error_interno_sin_datos`. | R1, R13 |
| D8. Dos creaciones concurrentes idénticas. | Dos tickets confirmados e identificadores distintos; no deduplicar. | `test_r3_creaciones_concurrentes` con clientes y sesiones independientes. | R2–R3 |
| A1. Espacios exteriores y texto Unicode. | Propuesta: conservar exactamente el texto y usar `strip()` solo para validar vacío. Confirmar antes de fijar esta expectativa. | Tras acordarlo, `test_r6_conserva_texto_original` con espacios, saltos y Unicode, consultando además por ID. | R1, R4, R6, R7, R11 |
| A2. Campos enviados por el cliente que genera el servidor y otros campos extra. | Propuesta: rechazarlos con 422; no permitir imponer `id`, `estado`, `nivel` o `asignado`. El spec permite también ignorarlos y necesita precisar la respuesta. | Tras acordarlo, `test_r2_campos_del_servidor_en_entrada` y `test_r1_campos_extra`. | R1–R2 |

## Observaciones sobre el spec, sin modificarlo

- **A1:** R1/R4 definen cómo detectar texto vacío y R6 pide conservar texto, pero no explicitan si los espacios exteriores se guardan. La propuesta anterior necesita confirmación del equipo.
- **A2:** R2 define los valores generados, pero no dice si una entrada que intenta fijarlos debe rechazarse o ignorarse. Confirmar esa respuesta observable; hasta entonces, no fijar el test definitivo de ese caso.
- Hay 13 criterios; la guía de fases recomienda proponer división a partir de unos 12. Se conserva el alcance solicitado, sin cambiar el spec ni partir el backlog.
- El spec remite a la constitución por códigos y formato de error, aunque allí no se definen. Se proponen aquí como decisiones técnicas; no se agregan requisitos al spec.
- La casilla MDA-1 del backlog usa `- []`, que el gate de trazabilidad no reconoce como `- [ ]`. Corregirlo por separado antes de usar ese gate como evidencia de cobertura de MDA-1; este trabajo no modifica el backlog.

## Validación

1. En cada tarea: escribir el test, ejecutar solo ese caso y registrar el fallo esperado de comportamiento; implementar lo mínimo y repetir hasta verde. Una falla de importación o de infraestructura inicial no cuenta como evidencia de comportamiento.
2. Los tests de aceptación usan HTTP contra FastAPI y PostgreSQL real en Compose. Usar una base exclusiva de tests, limpiar entre casos y comprobar ausencia de escrituras tras rechazos desde una sesión independiente. No usar una transacción externa que oculte los commits reales de la API.
3. Cubrir todas las prioridades admitidas; campos ausentes/vacíos; contacto sin formato; duplicados; lectura por ID; orden; los siete subconjuntos no vacíos de filtros; igualdad de cliente; filtros inválidos; privacidad en éxito, validación y error interno. Crear más de un ticket para demostrar que cada filtro excluye correctamente los no coincidentes.
4. Para persistencia, crear un ticket, cerrar sesión/reiniciar la aplicación y recuperarlo desde una instancia nueva conectada a la misma base. Para logs, usar marcadores sintéticos únicos en nombre y contacto y verificar su ausencia en logs capturados de aplicación, servidor y base, incluyendo trazas de error y validación.
5. Al implementar, la interfaz de validación será `docker compose run --rm test`: esperar DB sana, aplicar migraciones y ejecutar `pytest --cov=app --cov-report=term-missing --cov-fail-under=80 tests`. Configurar cobertura para medir solo aplicación, excluyendo tests y migraciones. El comando y los servicios son entregables pendientes, no verificaciones ya ejecutadas.
6. Ejecutar también `python evals/eval_spec.py specs/001-tickets/spec.md`, `python gates/trazabilidad.py` y lint según CI. El gate de nombres no demuestra comportamiento y no reconoce MDA-1 hasta corregir su casilla. Adaptar CI para levantar PostgreSQL real y exigir los mismos tests y cobertura que en local.
7. Cierre de implementación: R1–R13 con tests `test_r<n>_...` verdes, migración desde cero, lectura persistente, logs sin marcadores y cobertura ≥80%. No marcar la fase terminada ni extender alcance durante este trabajo documental.
