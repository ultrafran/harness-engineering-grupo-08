"""Migración reproducible, unicidad real y ausencia de fallback en memoria."""
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError


def test_r2_migracion_desde_cero_y_unicidad(engine, database_url, monkeypatch):
    schema = "migration_" + uuid4().hex
    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    url = make_url(database_url).update_query_dict({"options": f"-csearch_path={schema}"})
    monkeypatch.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
    migrated = create_engine(url, hide_parameters=True)
    config = Config("alembic.ini")
    try:
        assert not inspect(migrated).has_table("tickets", schema=schema)
        command.upgrade(config, "head")
        assert inspect(migrated).has_table("tickets", schema=schema)
        identifier = uuid4()
        insert = text("""
            INSERT INTO tickets (id, cliente, nombre, contacto, categoria, prioridad, descripcion)
            VALUES (:id, 'ACME', 'Sintético', 'interno', 'acceso', 'alta', 'pedido')
        """)
        with migrated.begin() as connection:
            connection.execute(insert, {"id": identifier})
        with migrated.connect() as connection:
            row = connection.execute(text("SELECT * FROM tickets")).mappings().one()
            assert row["estado"] == "abierto" and row["nivel"] == 1
            assert row["asignado"] is None and row["creado_en"] is not None
        with pytest.raises(IntegrityError), migrated.begin() as connection:
            connection.execute(insert, {"id": identifier})
        command.downgrade(config, "base")
        assert not inspect(migrated).has_table("tickets", schema=schema)
        command.upgrade(config, "head")
        assert inspect(migrated).has_table("tickets", schema=schema)
    finally:
        migrated.dispose()
        with engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))


def test_r1_base_indisponible_no_simula_persistencia(datos):
    from app.main import create_app

    with TestClient(create_app("postgresql+psycopg://synthetic:synthetic@127.0.0.1:1/missing")) as client:
        assert client.post("/tickets", json=datos).status_code == 500
