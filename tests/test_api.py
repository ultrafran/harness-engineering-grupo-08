"""Criterios R1–R13 por HTTP; verificaciones de escritura con otra conexión."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text


def filas(engine):
    with engine.connect() as connection:
        return connection.execute(text("SELECT * FROM tickets")).mappings().all()


def crear(client, datos, **changes):
    response = client.post("/tickets", json={**datos, **changes})
    assert response.status_code == 201, response.text
    return response.json()


def test_r1_crea_y_devuelve_todos_los_campos(client, datos, engine):
    ticket = crear(client, datos)
    assert set(ticket) == set(datos) | {
        "id", "estado", "nivel", "asignado", "vence_primera_respuesta_en", "vence_resolucion_en",
    }
    assert {key: ticket[key] for key in datos} == datos
    stored = filas(engine)
    assert len(stored) == 1
    assert str(stored[0]["id"]) == ticket["id"]
    assert {key: stored[0][key] for key in datos} == datos


def test_r2_identificador_estado_nivel_y_sin_asignar(client, datos):
    ticket = crear(client, datos)
    assert UUID(ticket["id"]).version == 4
    assert ticket["estado"] == "abierto"
    assert ticket["nivel"] == 1
    assert ticket["asignado"] is None


@pytest.mark.parametrize("extra", [
    {"id": str(uuid4())}, {"estado": "cerrado"}, {"nivel": 3},
    {"asignado": "persona"}, {"otro": "valor"},
    {"vence_primera_respuesta_en": "2026-12-01T00:00:00Z"},
    {"vence_resolucion_en": "2026-12-02T00:00:00Z"},
    {"vence_primera_respuesta_en": "2026-12-01T00:00:00Z", "vence_resolucion_en": "2026-12-02T00:00:00Z"},
])
def test_r2_campos_del_servidor_en_entrada(client, datos, engine, extra):
    assert client.post("/tickets", json={**datos, **extra}).status_code == 422
    assert filas(engine) == []


def test_r3_mismos_datos_dos_tickets(client, datos, engine):
    first, second = crear(client, datos), crear(client, datos)
    assert first["id"] != second["id"]
    assert len(filas(engine)) == 2


def test_r3_creaciones_concurrentes(database_url, datos, engine):
    from app.main import create_app

    apps = [create_app(database_url) for _ in range(2)]

    def send(index):
        with TestClient(apps[index]) as client:
            return crear(client, datos)

    with ThreadPoolExecutor(max_workers=2) as executor:
        tickets = list(executor.map(send, range(2)))
    assert len({ticket["id"] for ticket in tickets}) == 2
    assert len(filas(engine)) == 2


@pytest.mark.parametrize("campo", ["cliente", "nombre", "contacto", "categoria", "descripcion"])
@pytest.mark.parametrize("value", [None, "", "  \t\n", 42, [], {}])
def test_r4_payload_invalido_no_persiste(client, datos, engine, campo, value):
    assert client.post("/tickets", json={**datos, campo: value}).status_code == 422
    assert filas(engine) == []


@pytest.mark.parametrize("campo", ["cliente", "nombre", "contacto", "categoria", "descripcion"])
def test_r4_campos_ausentes(client, datos, engine, campo):
    del datos[campo]
    assert client.post("/tickets", json=datos).status_code == 422
    assert filas(engine) == []


@pytest.mark.parametrize("body", ["{", "null", "[]", '"texto"'])
def test_r4_json_invalido(client, engine, body):
    assert client.post("/tickets", content=body, headers={"Content-Type": "application/json"}).status_code == 422
    assert filas(engine) == []


@pytest.mark.parametrize("prioridad", ["baja", "media", "alta", "urgente"])
def test_r1_prioridades_admitidas(client, datos, prioridad):
    assert crear(client, datos, prioridad=prioridad)["prioridad"] == prioridad


@pytest.mark.parametrize("value", [None, "", "ALTA", "crítica", " alta ", 2, [], {}])
def test_r5_prioridad_invalida_no_persiste(client, datos, engine, value):
    assert client.post("/tickets", json={**datos, "prioridad": value}).status_code == 422
    assert filas(engine) == []


def test_r5_prioridad_ausente(client, datos, engine):
    del datos["prioridad"]
    assert client.post("/tickets", json=datos).status_code == 422
    assert filas(engine) == []


def test_r6_conserva_texto_original(client, datos):
    for field in ("cliente", "nombre", "contacto", "categoria", "descripcion"):
        datos[field] = f"  áé 漢字\n{field}  "
    ticket = crear(client, datos)
    assert {key: ticket[key] for key in datos} == datos
    assert client.get(f"/tickets/{ticket['id']}").json() == ticket


def test_r6_contacto_sin_validar_formato(client, datos):
    assert crear(client, datos)["contacto"] == "interno 1234"


def test_r7_persistencia_entre_instancias(client, database_url, datos):
    from app.main import create_app

    ticket = crear(client, datos)
    client.app.state.engine.dispose()
    with TestClient(create_app(database_url)) as other:
        response = other.get(f"/tickets/{ticket['id']}")
        assert response.status_code == 200
        assert response.json() == ticket


@pytest.mark.parametrize("identifier", ["no-existe", str(uuid4())])
def test_r8_id_malformado_e_inexistente(client, identifier):
    assert client.get(f"/tickets/{identifier}").status_code == 404


def test_r9_base_vacia(client):
    response = client.get("/tickets")
    assert response.status_code == 200
    assert response.json() == []


def test_r9_lista_todos_sin_paginar(client, datos):
    tickets = [crear(client, datos) for _ in range(105)]
    assert client.get("/tickets").json() == tickets[::-1]


def test_r9_desempate_estable(client, datos, engine):
    tickets = [crear(client, datos) for _ in range(3)]
    with engine.begin() as connection:
        connection.execute(text("UPDATE tickets SET creado_en = '2026-01-01T00:00:00Z'"))
    # Los vencimientos dependen del instante que acabamos de igualar.
    esperados = [client.get(f"/tickets/{ticket['id']}").json() for ticket in reversed(tickets)]
    assert client.get("/tickets").json() == esperados
    assert client.get("/tickets", params={"cliente": "ACME"}).json() == esperados


FILTERS = {"estado": "abierto", "prioridad": "alta", "cliente": "ACME"}
COMBINATIONS = [subset for size in (1, 2, 3) for subset in combinations(FILTERS, size)]


@pytest.mark.parametrize("keys", COMBINATIONS)
def test_r10_filtros_combinados(client, datos, keys):
    tickets = [crear(client, datos, **changes) for changes in (
        {}, {"cliente": "OTRO"}, {"prioridad": "urgente"},
        {"cliente": "OTRO", "prioridad": "urgente"}, {},
    )]
    filters = {key: FILTERS[key] for key in keys}
    expected = [t for t in tickets[::-1] if all(t[k] == v for k, v in filters.items())]
    assert client.get("/tickets", params=filters).json() == expected


def test_r10_sin_coincidencias(client, datos):
    crear(client, datos)
    assert client.get("/tickets", params={"cliente": "inexistente"}).json() == []


@pytest.mark.parametrize("query", ["cliente=ACME&cliente=ACME", "estado=abierto&estado=abierto", "prioridad=alta&prioridad=baja", "limit=1"])
def test_r10_query_repetida_o_desconocida(client, query):
    assert client.get(f"/tickets?{query}").status_code == 422


@pytest.mark.parametrize("cliente,expected", [("ACME", 1), ("acme", 0), ("AC", 0), (" ACME ", 0), ("", 0), ("' OR 1=1 --", 0)])
def test_r11_cliente_exacto_con_mayusculas(client, datos, cliente, expected):
    crear(client, datos)
    assert len(client.get("/tickets", params={"cliente": cliente}).json()) == expected


@pytest.mark.parametrize("field,value", [("estado", "cerrado"), ("estado", ""), ("prioridad", "crítica"), ("prioridad", ""), ("prioridad", "ALTA")])
@pytest.mark.parametrize("combined", [False, True])
def test_r12_rechaza_filtros_invalidos(client, field, value, combined):
    params = {**(FILTERS if combined else {}), field: value}
    assert client.get("/tickets", params=params).status_code == 422


def test_r13_logs_sin_nombre_ni_contacto(client, datos, caplog):
    caplog.set_level("INFO")
    datos.update(nombre="MARCADOR_NOMBRE_784", contacto="MARCADOR_CONTACTO_275")
    ticket = crear(client, datos)
    client.get(f"/tickets/{ticket['id']}")
    client.get("/tickets")
    invalid = client.post("/tickets", json={**datos, "prioridad": "invalida"})
    assert invalid.status_code == 422
    # Una clave extra y un filtro pueden contener los mismos datos sensibles.
    extra = client.post("/tickets", json={**datos, datos["nombre"]: datos["contacto"]})
    assert extra.status_code == 422
    for value in (datos["nombre"], datos["contacto"]):
        assert value not in caplog.text
        assert value not in invalid.text + extra.text


def test_r13_error_interno_sin_datos(client, datos, engine, caplog):
    caplog.set_level("INFO")
    # Fallo real de PostgreSQL después del INSERT, al intentar confirmar.
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE FUNCTION reject_commit() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'synthetic_commit_failure'; END $$
        """))
        connection.execute(text("""
            CREATE CONSTRAINT TRIGGER reject_commit AFTER INSERT ON tickets
            DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION reject_commit()
        """))
    try:
        response = client.post("/tickets", json={**datos, "nombre": "MARCADOR_NOMBRE_784", "contacto": "MARCADOR_CONTACTO_275"})
        assert response.status_code == 500
        assert filas(engine) == []
        for value in ("MARCADOR_NOMBRE_784", "MARCADOR_CONTACTO_275"):
            assert value not in response.text + caplog.text
    finally:
        with engine.begin() as connection:
            connection.execute(text("DROP TRIGGER reject_commit ON tickets"))
            connection.execute(text("DROP FUNCTION reject_commit()"))
    # El rollback no deja inutilizable la siguiente operación.
    crear(client, datos)


