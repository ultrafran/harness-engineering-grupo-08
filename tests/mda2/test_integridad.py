"""Integridad bajo concurrencia y errores diferidos reales de PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
def test_r12_rollback_commit_real(client, ocupado, snapshot, engine, caplog, operation):
    table, event = ("tickets", "UPDATE") if operation == "asignacion" else ("respuestas", "INSERT")
    before = snapshot()
    caplog.set_level("INFO")
    with engine.begin() as connection:
        connection.execute(text("""CREATE FUNCTION reject_mda2() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'synthetic_mda2_commit_failure'; END $$"""))
        connection.execute(text(f"""CREATE CONSTRAINT TRIGGER reject_mda2 AFTER {event} ON {table}
            DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION reject_mda2()"""))
    try:
        body = {"persona_id": "persona-003"} if operation == "asignacion" else {"autor_id": "persona-003", "texto": "MARCADOR_NOMBRE_MDA2 MARCADOR_CONTACTO_MDA2"}
        method = client.put if operation == "asignacion" else client.post
        response = method(f"/tickets/{ocupado['id']}/{operation}", json=body)
        assert response.status_code == 500
        assert snapshot() == before
        assert "MARCADOR_NOMBRE_MDA2" not in caplog.text + response.text
        assert "MARCADOR_CONTACTO_MDA2" not in caplog.text + response.text
    finally:
        with engine.begin() as connection:
            connection.execute(text(f"DROP TRIGGER reject_mda2 ON {table}"))
            connection.execute(text("DROP FUNCTION reject_mda2()"))
    assert method(f"/tickets/{ocupado['id']}/{operation}", json=body).status_code in (200, 201)


def test_r10_respuestas_concurrentes_sin_perdidas(client, ticket, database_url):
    from app.main import create_app

    apps = [create_app(database_url) for _ in range(4)]
    barrier = Barrier(4)
    def send(index):
        with TestClient(apps[index]) as concurrent:
            barrier.wait(timeout=10)
            return concurrent.post(f"/tickets/{ticket['id']}/respuestas", json={"autor_id": "persona-010", "texto": "Respuesta duplicada concurrente"})
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(send, range(4)))
    assert all(response.status_code == 201 for response in responses)
    ids = {response.json()["id"] for response in responses}
    assert len(ids) == 4
    history = client.get(f"/tickets/{ticket['id']}").json()["respuestas"]
    assert {answer["id"] for answer in history} == ids
    assert [answer["registrada_en"] for answer in history] == sorted(answer["registrada_en"] for answer in history)


def test_r12_responder_y_reasignar_concurrentes(client, ocupado, database_url):
    from app.main import create_app

    before = client.get(f"/tickets/{ocupado['id']}").json()
    apps = [create_app(database_url) for _ in range(4)]
    barrier = Barrier(4)
    def send(index):
        with TestClient(apps[index]) as concurrent:
            barrier.wait(timeout=10)
            if index % 2:
                return concurrent.put(f"/tickets/{ocupado['id']}/asignacion", json={"persona_id": f"persona-{index + 1:03}"})
            return concurrent.post(f"/tickets/{ocupado['id']}/respuestas", json={"autor_id": "persona-009", "texto": "Respuesta concurrente"})
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(send, range(4)))
    assert [response.status_code for response in responses] == [201, 200, 201, 200]
    after = client.get(f"/tickets/{ocupado['id']}").json()
    assert after["asignado"] in ("persona-002", "persona-004")
    assert len(after["respuestas"]) == 3
    assert after["respuestas"][0] == before["respuestas"][0]
    protected = set(before) - {"asignado", "respuestas"}
    assert {k: after[k] for k in protected} == {k: before[k] for k in protected}


def test_r12_privacidad_logs_escrituras(client, ocupado, caplog):
    from app.catalogo import CatalogoIndisponible

    caplog.set_level("INFO")
    payload = {"autor_id": "persona-001", "texto": "MARCADOR_NOMBRE_MDA2 MARCADOR_CONTACTO_MDA2"}
    url = f"/tickets/{ocupado['id']}/respuestas"
    assert client.post(url, json=payload).status_code == 201
    invalid = client.post(url, json={**payload, "MARCADOR_NOMBRE_MDA2": "MARCADOR_CONTACTO_MDA2"})
    assert invalid.status_code == 422
    class Caido:
        def existe(self, persona_id):
            raise CatalogoIndisponible("MARCADOR_NOMBRE_MDA2 MARCADOR_CONTACTO_MDA2")
    client.app.state.catalogo = Caido()
    failure = client.post(url, json=payload)
    assert failure.status_code == 503
    for marker in ("MARCADOR_NOMBRE_MDA2", "MARCADOR_CONTACTO_MDA2"):
        assert marker not in caplog.text + invalid.text + failure.text


def test_r12_catalogo_no_necesita_dos_conexiones(database_url, datos, monkeypatch):
    from sqlalchemy import create_engine
    import app.main as main_module

    def limited_engine(*args, **kwargs):
        return create_engine(*args, **kwargs, pool_size=1, max_overflow=0, pool_timeout=0.5)
    monkeypatch.setattr(main_module, "create_engine", limited_engine)
    with TestClient(main_module.create_app(database_url)) as single_connection:
        ticket = single_connection.post("/tickets", json=datos).json()
        assigned = single_connection.put(f"/tickets/{ticket['id']}/asignacion", json={"persona_id": "persona-001"})
        assert assigned.status_code == 200, assigned.text
        answered = single_connection.post(f"/tickets/{ticket['id']}/respuestas", json={"autor_id": "persona-002", "texto": "Respuesta sintética"})
        assert answered.status_code == 201, answered.text
