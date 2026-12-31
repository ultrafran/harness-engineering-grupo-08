"""Aceptación por HTTP contra PostgreSQL real, sin transacción externa."""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


@pytest.fixture(scope="session")
def database_url():
    url = os.environ["TEST_DATABASE_URL"]
    parsed = make_url(url)
    # No truncar una base de desarrollo por un error de configuración.
    if parsed.get_backend_name() != "postgresql" or parsed.host != "test-db":
        raise RuntimeError("Los tests requieren PostgreSQL en el servicio test-db")
    return url


@pytest.fixture(scope="session")
def engine(database_url):
    engine = create_engine(database_url, hide_parameters=True)
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def clean_database(engine):
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE respuestas, tickets RESTART IDENTITY"))
    yield
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE respuestas, tickets RESTART IDENTITY"))


@pytest.fixture
def client(database_url):
    from app.main import create_app

    with TestClient(create_app(database_url)) as client:
        yield client


@pytest.fixture
def datos():
    return {
        "cliente": "ACME", "nombre": "Ana Sintética",
        "contacto": "interno 1234", "categoria": "acceso",
        "prioridad": "alta", "descripcion": "No puedo entrar",
    }
