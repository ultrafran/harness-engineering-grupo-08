# Grupo 8 · Mesa de Ayuda

## Qué es
Prueba de concepto en `experimental/mesa-de-ayuda`. El grupo lleva la entrega por separado. Mantener la muestra independiente de main. Consultar [constitución](constitution.md) para las reglas y [README](README.md) para las historias.

## Dónde está cada cosa
El [backlog](specs/backlog.md) ordena las fases. Cada carpeta specs/NNN-tema contiene spec.md, plan.md y tasks.md. Los cambios de esquema se agregan en app/sql. La evidencia de entrega queda en docs.

## Cómo se corre
- Con aplicación, usar `docker compose up --build -d api` y `docker compose run --build --rm tests`. Reservar mesa_test para pruebas destructivas sobre datos ficticios.
- Desde la raíz, correr `python gates/trazabilidad.py` y `python evals/eval_spec.py` con Python 3.12. Ver comandos del kit en [.github/workflows/gates.yml](.github/workflows/gates.yml).

## Cómo trabajamos
Leer el spec de la fase antes de editar. Si una decisión no se desprende del repo, preguntarla y registrar las hipótesis pendientes. Usar MDA-n en la rama y el commit. Empezar cada tarea con un test en tests/test_mdaN.py llamado test_rN_descripcion. Registrar fallo, cambio y resultado. Actualizar el plan si se modifica una decisión.
Al revisar, contrastar diff, spec y pruebas sin editar. Comprobar simultaneidad, vencimientos y anonimización. Informar verificaciones omitidas. La aprobación y la integración corresponden a otra persona.

## Qué no se toca
No leer secretos ni incluir correos, grabaciones o información real. No modificar migraciones aplicadas. No publicar ni cambiar sistemas externos sin autorización.
