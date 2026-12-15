import os

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db import conectar


@pytest.fixture
def api():
    if os.environ.get("PGDATABASE") != "mesa_test":
        pytest.fail("Se requiere una base aislada mesa_test")
    with TestClient(app) as client:
        with conectar() as db:
            assert db.info.dbname == "mesa_test"
            db.execute("TRUNCATE tickets CASCADE")
        yield client


@pytest.fixture
def datos():
    return dict(cliente="ACME", nombre="Ana Sintética", contacto="demo@example.test",
                categoria="acceso", prioridad="alta", descripcion="No puedo entrar")


@pytest.fixture
def crear(api, datos):
    def alta(**otros):
        r = api.post("/tickets", json=datos | otros)
        assert r.status_code == 201, r.text
        return r.json()
    return alta


@pytest.fixture
def ruta(crear):
    return "/tickets/" + crear()["id"]
