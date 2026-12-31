"""El catálogo de aceptación también tiene un adaptador SQL real."""
import pytest
from sqlalchemy import text


@pytest.mark.parametrize("identifier,expected", [("persona-001", True), ("persona-010", True), ("inexistente", False), ("PERSONA-001", False), (" persona-001 ", False)])
def test_r3_catalogo_postgres_exacto(engine, identifier, expected):
    from app.catalogo import CatalogoPostgres
    assert CatalogoPostgres(engine).existe(identifier) is expected


def test_r1_seed_diez_usuarios_idempotente(engine):
    from app.seed import seed_usuarios

    with engine.connect() as connection:
        original = connection.execute(text("SELECT * FROM usuarios ORDER BY id")).mappings().all()
    assert len(original) == 10
    assert [row["id"] for row in original] == [f"persona-{i:03}" for i in range(1, 11)]
    assert any(not row["activo"] for row in original)
    assert all(row["contacto"].endswith("@example.test") for row in original)
    assert seed_usuarios(engine) == 0
    assert seed_usuarios(engine) == 0
    with engine.connect() as connection:
        assert connection.execute(text("SELECT * FROM usuarios ORDER BY id")).mappings().all() == original
    with engine.begin() as connection:
        connection.execute(text("UPDATE usuarios SET nombre='Nombre sintético modificado' WHERE id='persona-001'"))
    try:
        seed_usuarios(engine)
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT nombre FROM usuarios WHERE id='persona-001'")) == "Nombre sintético modificado"
    finally:
        with engine.begin() as connection:
            connection.execute(text("UPDATE usuarios SET nombre=:nombre WHERE id='persona-001'"), {"nombre": original[0]["nombre"]})


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
def test_r3_catalogo_sql_indisponible_no_modifica(client, ocupado, snapshot, engine, operation):
    # El adaptador real falla sobre una tabla real temporalmente no disponible.
    before = snapshot()
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE usuarios RENAME TO usuarios_temporal"))
    try:
        body = {"persona_id": "persona-001"} if operation == "asignacion" else {"autor_id": "persona-001", "texto": "Nueva"}
        method = client.put if operation == "asignacion" else client.post
        response = method(f"/tickets/{ocupado['id']}/{operation}", json=body)
        assert response.status_code == 503
        assert response.json() == {"detail": {"code": "catalogo_indisponible"}}
        assert snapshot() == before
        # Las lecturas históricas funcionan sin el catálogo.
        assert client.get(f"/tickets/{ocupado['id']}").status_code == 200
    finally:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE usuarios_temporal RENAME TO usuarios"))


def test_r3_proveedor_inyectable(client, ticket):
    class CatalogoSintetico:
        def existe(self, persona_id):
            return persona_id == "fixture-sintetico"
    client.app.state.catalogo = CatalogoSintetico()
    response = client.put(f"/tickets/{ticket['id']}/asignacion", json={"persona_id": "fixture-sintetico"})
    assert response.status_code == 200


def test_r1_seed_cli_no_expone_datos(engine, monkeypatch, capsys):
    from app.seed import main

    assert main() == 0
    assert "0 nuevos" in capsys.readouterr().out
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://MARCADOR_NOMBRE_SEED:MARCADOR_CONTACTO_SEED@127.0.0.1:1/missing")
    assert main() == 1
    captured = capsys.readouterr()
    assert "No se pudo completar" in captured.err
    assert "MARCADOR_" not in captured.out + captured.err
