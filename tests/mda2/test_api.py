"""R1–R12 de MDA-2; validación por HTTP sobre PostgreSQL."""
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text


def asignar(client, ticket, persona="persona-001"):
    return client.put(f"/tickets/{ticket['id']}/asignacion", json={"persona_id": persona})


def responder(client, ticket, autor="persona-002", texto="Respuesta sintética"):
    return client.post(f"/tickets/{ticket['id']}/respuestas", json={"autor_id": autor, "texto": texto})


def detalle(client, ticket):
    response = client.get(f"/tickets/{ticket['id']}")
    assert response.status_code == 200
    return response.json()


def test_r1_asignar_y_reasignar(client, ticket, engine):
    for persona in ("persona-001", "persona-002", "persona-002", "persona-010"):
        response = asignar(client, ticket, persona)
        assert response.status_code == 200, response.text
        assert response.json() == {"asignado": persona}
        assert detalle(client, ticket)["asignado"] == persona
        with engine.connect() as connection:
            assert connection.scalar(text("SELECT asignado FROM tickets WHERE id=:id"), {"id": UUID(ticket["id"])}) == persona


def test_r2_rechaza_desasignar(client, ocupado, snapshot):
    before = snapshot()
    assert asignar(client, ocupado, None).status_code == 422
    assert client.delete(f"/tickets/{ocupado['id']}/asignacion").status_code in (404, 405)
    assert snapshot() == before


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
@pytest.mark.parametrize("value", [None, "", "   ", 1, True, [], {}, "persona-inexistente", "PERSONA-001", " persona-001 ", "' OR 1=1 --"])
def test_r3_id_invalido_no_modifica(client, ocupado, snapshot, operation, value):
    body = {"persona_id": value} if operation == "asignacion" else {"autor_id": value, "texto": "Nueva"}
    method = client.put if operation == "asignacion" else client.post
    before = snapshot()
    assert method(f"/tickets/{ocupado['id']}/{operation}", json=body).status_code == 422
    assert snapshot() == before


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
def test_r3_id_ausente_no_modifica(client, ocupado, snapshot, operation):
    before = snapshot()
    body = {} if operation == "asignacion" else {"texto": "Respuesta"}
    method = client.put if operation == "asignacion" else client.post
    assert method(f"/tickets/{ocupado['id']}/{operation}", json=body).status_code == 422
    assert snapshot() == before


@pytest.mark.parametrize("identifier", ["no-existe", str(uuid4())])
@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
def test_r4_ticket_inexistente_precede_catalogo(client, snapshot, identifier, operation):
    class NoConsultar:
        def existe(self, persona_id):
            raise AssertionError("No se debe consultar el catálogo")
    client.app.state.catalogo = NoConsultar()
    body = {"persona_id": "no-existe"} if operation == "asignacion" else {"autor_id": "no-existe", "texto": "Respuesta"}
    method = client.put if operation == "asignacion" else client.post
    before = snapshot()
    assert method(f"/tickets/{identifier}/{operation}", json=body).status_code == 404
    assert snapshot() == before


@pytest.mark.parametrize("assigned", [False, True])
@pytest.mark.parametrize("autor", ["persona-002", "persona-010"])
def test_r5_registra_texto_autor_y_fecha(client, ticket, engine, assigned, autor):
    if assigned:
        assert asignar(client, ticket).status_code == 200
    started = datetime.now(timezone.utc)
    original = "  Respuesta áé 漢字\ncon espacios  "
    response = responder(client, ticket, autor, original)
    ended = datetime.now(timezone.utc)
    assert response.status_code == 201, response.text
    answer = response.json()
    assert set(answer) == {"id", "texto", "autor_id", "registrada_en"}
    assert UUID(answer["id"]).version == 4
    assert answer["texto"] == original and answer["autor_id"] == autor
    assert started <= datetime.fromisoformat(answer["registrada_en"].replace("Z", "+00:00")) <= ended
    with engine.connect() as connection:
        stored = connection.execute(text("SELECT * FROM respuestas")).mappings().one()
        assert stored["texto"] == original and stored["autor_id"] == autor
    assert detalle(client, ticket)["asignado"] == ("persona-001" if assigned else None)


@pytest.mark.parametrize("value", [None, "", " \t\n ", 22, False, [], {}])
def test_r6_entrada_invalida_no_modifica(client, ocupado, snapshot, value):
    before = snapshot()
    assert responder(client, ocupado, texto=value).status_code == 422
    assert snapshot() == before


def test_r6_texto_ausente(client, ocupado, snapshot):
    before = snapshot()
    assert client.post(f"/tickets/{ocupado['id']}/respuestas", json={"autor_id": "persona-001"}).status_code == 422
    assert snapshot() == before


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
@pytest.mark.parametrize("extra", [{"id": str(uuid4())}, {"registrada_en": "2000-01-01T00:00:00Z"}, {"nivel": 3}])
def test_r6_campos_extra(client, ocupado, snapshot, operation, extra):
    body = {"persona_id": "persona-001"} if operation == "asignacion" else {"autor_id": "persona-001", "texto": "Nueva"}
    method = client.put if operation == "asignacion" else client.post
    before = snapshot()
    assert method(f"/tickets/{ocupado['id']}/{operation}", json={**body, **extra}).status_code == 422
    assert snapshot() == before


@pytest.mark.parametrize("operation", ["asignacion", "respuestas"])
@pytest.mark.parametrize("body", ["{", "null", "[]", '"texto"'])
def test_r6_json_invalido(client, ocupado, snapshot, operation, body):
    method = client.put if operation == "asignacion" else client.post
    before = snapshot()
    assert method(f"/tickets/{ocupado['id']}/{operation}", content=body, headers={"Content-Type": "application/json"}).status_code == 422
    assert snapshot() == before


def test_r7_detalle_completo_y_persistente(client, ocupado, datos, database_url):
    from app.main import create_app
    from fastapi.testclient import TestClient

    other = client.post("/tickets", json=datos).json()
    answers = [responder(client, ocupado, texto=f"Respuesta {i}").json() for i in range(102)]
    expected = detalle(client, ocupado)
    assert len(expected["respuestas"]) == 103
    assert expected["respuestas"][1:] == answers
    assert detalle(client, other)["respuestas"] == []
    client.app.state.engine.dispose()
    with TestClient(create_app(database_url)) as fresh:
        assert detalle(fresh, ocupado) == expected
    listed = client.get("/tickets").json()
    assert all("respuestas" not in row for row in listed)
    assert next(t for t in listed if t["id"] == ocupado["id"])["asignado"] == "persona-001"


def test_r7_lectura_independiente_del_catalogo(client, ocupado, snapshot):
    expected = detalle(client, ocupado)
    class NoConsultar:
        def existe(self, persona_id):
            raise AssertionError("El catálogo no debe usarse al leer")
    client.app.state.catalogo = NoConsultar()
    assert detalle(client, ocupado) == expected
    assert client.get("/tickets").status_code == 200


def test_r8_orden_cronologico_y_desempate(client, ticket, engine):
    answers = [responder(client, ticket, texto=str(i)).json() for i in range(3)]
    assert detalle(client, ticket)["respuestas"] == answers
    with engine.begin() as connection:
        connection.execute(text("UPDATE respuestas SET registrada_en='2026-01-01T00:00:00Z'"))
    for _ in range(2):
        assert [a["id"] for a in detalle(client, ticket)["respuestas"]] == [a["id"] for a in answers]
    with engine.begin() as connection:
        connection.execute(text("UPDATE respuestas SET registrada_en='2025-01-01T00:00:00Z' WHERE id=:id"), {"id": UUID(answers[2]["id"])})
    assert [a["id"] for a in detalle(client, ticket)["respuestas"]] == [answers[2]["id"], answers[0]["id"], answers[1]["id"]]


@pytest.mark.parametrize("method", ["put", "patch", "delete"])
def test_r9_historial_inmutable(client, ocupado, snapshot, method):
    answer = detalle(client, ocupado)["respuestas"][0]
    before = snapshot()
    response = client.request(method.upper(), f"/tickets/{ocupado['id']}/respuestas/{answer['id']}", json={"texto": "Editada"})
    assert response.status_code in (404, 405)
    assert snapshot() == before


def test_r10_respuestas_iguales_se_conservan(client, ticket):
    first, second = responder(client, ticket), responder(client, ticket)
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
    assert detalle(client, ticket)["respuestas"] == [first.json(), second.json()]


def test_r11_ticket_sin_asignacion_ni_respuestas(client, ticket):
    assert detalle(client, ticket) == {**ticket, "respuestas": []}


def test_r12_operaciones_preservan_ticket_e_historia(client, ocupado):
    before = detalle(client, ocupado)
    assert asignar(client, ocupado, "persona-003").status_code == 200
    after = detalle(client, ocupado)
    assert after == {**before, "asignado": "persona-003"}
    response = responder(client, ocupado)
    assert response.status_code == 201
    assert detalle(client, ocupado) == {**after, "respuestas": after["respuestas"] + [response.json()]}
