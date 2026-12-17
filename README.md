# Mesa de Ayuda

Una API para gestionar tickets de soporte con SLA y escalamiento. Este repo arranca vacío: lo
construimos entre todos, de a una fase por vez, trabajando con un agente de código.

## Input de los stakeholders

- Lucía, de ingeniería, quiere un servicio confiable sobre un stack popular y fácil de mantener:
  Python con FastAPI, PostgreSQL como base de datos, pruebas con pytest y todo corriendo con Docker
  Compose.
- Martín, de producto, tiene un conjunto de funcionalidades sobre tickets: crearlos (cliente,
  categoría, prioridad, descripción), asignarlos, responderlos, escalarlos de nivel (1, 2 y 3) y
  cerrarlos. Cada prioridad tiene un SLA de primera respuesta y de resolución; cuando un SLA se
  vence, el ticket se marca y se escala.
- Sofía, de operaciones, quiere ver cómo viene el trabajo: tickets abiertos por nivel y
  cumplimiento de SLA.

## Historias cargadas en Jira

Martín ya cargó estas historias. Las claves son las de Jira; el número no es el orden de trabajo.

- **MDA-1** Crear y consultar tickets.
- **MDA-2** Asignar y responder tickets.
- **MDA-3** Cerrar tickets.
- **MDA-4** SLA por prioridad: vencimientos de primera respuesta y de resolución.
- **MDA-5** Escalar de nivel (1, 2 y 3).
- **MDA-6** SLA vencido: marcar el ticket y escalarlo.
- **MDA-7** Reportes para operaciones: abiertos por nivel y cumplimiento de SLA.

## Cómo arranca cada grupo

Cada grupo trabaja en su propio fork de este repo. Este repo queda con el punto de partida y para
las demos de clase.

1. Un integrante hace el fork con el nombre `harness-engineering-danaide-grupo-NN` (por ejemplo,
   `harness-engineering-danaide-grupo-03`, con el número del Sheet de grupos) y suma al resto del
   grupo como colaboradores (Settings, Collaborators).
2. Cada integrante clona el fork: `git clone https://github.com/<usuario>/harness-engineering-danaide-grupo-NN.git`.
3. Una rama por fase, con la clave de la historia en el nombre: `git switch -c MDA-1-tickets`.
4. El PR va al `main` **del fork**. Al abrirlo, GitHub propone como destino este repo: cambiar
   "base repository" por el fork del grupo.
5. Otro integrante revisa el PR y el grupo lo mergea. Ese merge cierra la fase.
6. El link del fork va en la columna **Fork (GitHub)** del Sheet de grupos.

Para los gates en CI, habilitar las Actions en la pestaña **Actions** del fork: GitHub las deja
apagadas en los forks. Si este README cambia después de hacer el fork, el botón **Sync fork** trae
los cambios.

**¿El grupo no llegó con su spec 001?** La rama `referencia/clase-01` trae constitución, setlist y
spec 001, sin código. Un fork hecho solo con `main` (la opción que GitHub deja tildada) no la tiene,
y **Sync fork** tampoco la trae. Para arrancar MDA-1 desde ahí:

```bash
git remote add upstream https://github.com/deployr-ai/harness-engineering-danaide.git
git fetch upstream referencia/clase-01
git switch -c MDA-1-tickets upstream/referencia/clase-01
```

Antes de la clase 3, el grupo reescribe la constitución con su propia entrevista.

## Cómo trabajamos

- `constitution.md`: los acuerdos del proyecto. Cambian poco y con acuerdo del equipo.
- `specs/backlog.md`: el orden de los temas. Fases chicas, en orden de implementación, cada una con
  su historia `MDA-n`. El orden y el tamaño de las fases los decide el equipo. Se revisa entre fase
  y fase.
- `specs/NNN-<tema>/spec.md`: el spec de cada fase, antes de escribir código.

Todos los datos del proyecto son sintéticos: no uses datos reales de personas ni de sistemas.

## Ejecutar MDA-1

Requisito local: Docker Desktop con motor Linux y Docker Compose. La imagen instala Python y
las dependencias fijadas en `requirements.lock`; no hace falta instalar Python en el host.
Todos los datos y credenciales locales de Compose son sintéticos; el puerto se publica solo en localhost.

```bash
docker compose up --build -d api
```

La API queda en http://localhost:8000 y su documentación interactiva en
http://localhost:8000/docs. El arranque espera a PostgreSQL y aplica las migraciones Alembic.
La base de desarrollo usa un volumen persistente; los tests usan otro servicio sin compartir datos.

```bash
# Ejemplo con datos sintéticos; en PowerShell usar curl.exe.
curl -X POST http://localhost:8000/tickets -H 'Content-Type: application/json' -d '{"cliente":"ACME","nombre":"Persona Sintética","contacto":"interno 1234","categoria":"acceso","prioridad":"alta","descripcion":"Pedido de prueba"}'
curl 'http://localhost:8000/tickets?estado=abierto&prioridad=alta&cliente=ACME'
curl http://localhost:8000/tickets/ID_DEVUELTO
```

La creación devuelve 201; consultar/listar, 200; inexistente, 404; entrada inválida, 422.
Los textos conservan sus espacios originales, pero no pueden estar vacíos al recortarlos para
validar. Los campos extra se rechazan, incluidos los que genera el servidor. No hay autenticación
ni paginación en esta fase. No se registran cuerpos, queries HTTP ni parámetros SQL en los logs.

```bash
# API contra PostgreSQL real, migraciones y cobertura mínima 80%.
docker compose run --build --rm test
# Lint y verificaciones del repositorio.
docker compose run --no-deps --rm test ruff check .
docker compose run --no-deps --rm test python evals/eval_spec.py specs/001-tickets/spec.md
docker compose run --no-deps --rm test python gates/trazabilidad.py
docker compose run --no-deps --rm test pytest -q gates/tests evals/tests
# Detener servicios; conserva el volumen de desarrollo.
docker compose --profile test down
```

El servicio `test` levanta automáticamente `test-db`, aplica migraciones y devuelve un código
distinto de cero si falla un test o la cobertura. `test-db` es efímero; la suite rechaza una URL
que apunte al servicio de desarrollo. Para actualizar dependencias, ajustar los rangos en
`requirements*.txt`, regenerar `requirements.lock` en Python 3.12/Linux y volver a validar.

Evidencia y decisiones de MDA-1: [validación](specs/001-tickets/validation.md),
[plan](specs/001-tickets/plan.md) y [tareas](specs/001-tickets/tasks.md).
