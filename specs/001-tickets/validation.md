# MDA-1 — Evidencia de implementación

Fecha: 17/12/2026. Rama: `MDA-1-tickets`.

## Decisiones confirmadas

El equipo confirmó en esta conversación conservar exactamente los textos recibidos (validando
vacío mediante `strip()`) y rechazar con 422 los campos extra, incluidos `id`, `estado`, `nivel`
y `asignado`. El spec no se modificó. Se corrigió solamente la sintaxis de la casilla de MDA-1
en el backlog, de `- []` a `- [ ]`; la fase continúa abierta para revisión del equipo.

## Secuencia test → fallo → implementación

1. **T01:** la primera ejecución llegó a PostgreSQL real y falló con `UndefinedTable` al intentar
   limpiar `tickets`: todavía no existía el esquema. Es evidencia de infraestructura pendiente,
   no de comportamiento implementado.
2. **T02:** se agregó la migración Alembic y se ejecutó desde la base vacía. La suite pudo acceder
   al esquema y ejecutar las solicitudes HTTP.
3. **T03–T11:** antes de agregar las rutas se ejecutaron 99 casos: **97 fallaron y 2 pasaron**.
   Las creaciones, validaciones, listados y consultas fallaron por rutas ausentes (404).
   Los dos casos de inexistente ya devolvían 404 y no se fabricó un fallo para ellos.
4. Se implementaron los contratos de entrada/salida, operaciones transaccionales y rutas;
   la misma suite pasó **99/99**, con **100% de cobertura de líneas de aplicación**.
   Los casos de concurrencia y privacidad pasaron con esas protecciones iniciales; no se
   introdujeron defectos artificiales para forzar un ciclo rojo adicional.
5. **T01/T02/T07/T11:** se agregaron pruebas de base indisponible, migración en un esquema
   independiente desde cero, downgrade/upgrade, unicidad en PostgreSQL y servidor Uvicorn real.
   Resultado: **102/102 tests**, **100% de cobertura** (130 sentencias de aplicación).
6. **T12:** se configuró CI para construir la misma imagen, ejecutar lint, aceptación con
   PostgreSQL, cobertura mínima 80%, tests de gates/evals y chequeo de logs de PostgreSQL.
   Las dependencias transitivas quedaron fijadas en `requirements.lock`.

## Comandos reproducibles

```bash
docker compose run --build --rm test
docker compose run --no-deps --rm test ruff check .
docker compose run --no-deps --rm test python evals/eval_spec.py specs/001-tickets/spec.md
docker compose run --no-deps --rm test python gates/trazabilidad.py
docker compose run --no-deps --rm test pytest -q gates/tests evals/tests
```

La suite hace solicitudes HTTP contra FastAPI y conexiones independientes a PostgreSQL real
para comprobar commits, rechazos sin escritura y rollback después de un fallo diferido durante
commit. También levanta Uvicorn como proceso separado para comprobar logs reales de servidor.
El test de persistencia elimina el pool de la primera aplicación y consulta desde otra instancia.
La prueba de concurrencia usa aplicaciones y sesiones independientes. Los siete subconjuntos
no vacíos de filtros se contrastan con tickets coincidentes y distractores; estado solo puede
ser `abierto` en MDA-1.

La configuración de logs usa mensajes de operación sin valores recibidos, errores HTTP sin eco
de entrada, acceso de Uvicorn desactivado y PostgreSQL sin SQL, parámetros ni detalles de fila.
El workflow inspecciona los logs de la base buscando los marcadores sintéticos usados por la suite.
Las opciones de privacidad de SQLAlchemy y los manejadores de error se contrastaron con sus
[opciones de engine](https://docs.sqlalchemy.org/en/20/core/engines.html#hiding-parameters) y
[documentación de errores de FastAPI](https://fastapi.tiangolo.com/tutorial/handling-errors/).

## Resultados finales con dependencias fijadas

| Verificación | Resultado |
|---|---|
| Suite completa con PostgreSQL en Compose | 102 tests aprobados, sin advertencias |
| Cobertura de aplicación | 100% (130/130 sentencias); umbral exigido 80% |
| Ruff | Sin hallazgos |
| Tests de gates y evals | 14 aprobados |
| Evaluador del spec | 80/100, supera umbral 70; descuento por 13 criterios |
| Trazabilidad | R1–R13 con test; MDA-1 sin marcar |
| Logs de PostgreSQL | Sin los marcadores personales sintéticos de la suite |
| Control negativo de cobertura | Solo `test_r9_base_vacia` con umbral 100% obtiene 80,77% y devuelve código 1, como se esperaba |

El control negativo se ejecutó aparte de la aceptación completa; no cambia su resultado de 100%.
No se ejecutó el workflow remoto ni se marcó la fase como cerrada.

## Límites

Los tests pasan localmente dentro de Docker; ejecutar GitHub Actions requiere publicar la rama,
acción que no forma parte de esta implementación local. El análisis de secretos de la historia
permanece en el workflow existente y no se presenta como ejecutado localmente. La cobertura de
líneas y el gate de nombres complementan los tests de comportamiento; no los reemplazan.
La casilla del backlog queda sin marcar, pendiente de la revisión y cierre por el equipo.
