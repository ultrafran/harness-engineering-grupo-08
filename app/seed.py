"""Seed idempotente: diez usuarios de catálogo, sin credenciales de autenticación."""
import os
import sys

from sqlalchemy import Engine, create_engine
from sqlalchemy.dialects.postgresql import insert

from app.models import Usuario

USUARIOS = tuple(
    {"id": f"persona-{i:03}", "nombre": f"Usuario Sintético {i:02}",
     "contacto": f"usuario{i:02}@example.test", "activo": i <= 8}
    for i in range(1, 11)
)


def seed_usuarios(engine: Engine) -> int:
    with engine.begin() as connection:
        result = connection.execute(insert(Usuario).values(list(USUARIOS)).on_conflict_do_nothing(index_elements=[Usuario.id]).returning(Usuario.id))
        return len(result.all())


def main() -> int:
    engine = None
    try:
        engine = create_engine(os.environ["DATABASE_URL"], hide_parameters=True)
        added = seed_usuarios(engine)
        print(f"Seed de usuarios completado: {added} nuevos")
        return 0
    except Exception:
        # Un fallo de seed no debe iniciar la API ni imprimir datos del driver.
        print("No se pudo completar el seed de usuarios", file=sys.stderr)
        return 1
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
