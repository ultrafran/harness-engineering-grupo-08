from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app.main import app


def test_r1_persistencia(crear, datos):
    t = crear()
    assert datos.items() <= t.items()
    with TestClient(app) as nuevo:
        assert nuevo.get("/tickets/" + t["id"]).json() == t


def test_r2_inicial(crear):
    t = crear()
    assert (t["estado"], t["nivel"], t["asignado"]) == ("abierto", 1, None)


def test_r3_repetidos(crear):
    assert crear()["id"] != crear()["id"]


@pytest.mark.parametrize("campo", ["cliente", "nombre", "contacto", "categoria", "descripcion"])
def test_r4_obligatorios(api, datos, campo):
    for valor in [" ", None, 42, "a\x00b"]:
        assert api.post("/tickets", json=datos | {campo: valor}).status_code == 422
    del datos[campo]
    assert api.post("/tickets", json=datos).status_code == 422
    assert api.get("/tickets").json() == []


def test_r5_prioridad_invalida(api, datos):
    assert api.post("/tickets", json=datos | {"prioridad": "critica"}).status_code == 422
    assert api.get("/tickets").json() == []


def test_r6_contacto_libre(crear):
    assert crear(contacto="interno 10")["contacto"] == "interno 10"


def test_r7_consulta(api, crear):
    t = crear()
    assert api.get("/tickets/" + t["id"]).json() == t


def test_r8_ausente(api):
    assert api.get(f"/tickets/{uuid4()}").status_code == 404


def test_r9_orden(api, crear):
    a, b = crear(), crear()
    assert api.get("/tickets").json() == [b, a]


def test_r10_combinacion(api, crear):
    crear(cliente="Otra")
    crear(prioridad="baja")
    t = crear()
    assert api.get("/tickets?cliente=ACME&estado=abierto&prioridad=alta").json() == [t]


def test_r11_coincidencia_exacta(api, crear):
    crear()
    assert api.get("/tickets?cliente=acme").json() == []


def test_r1_cliente_sin_espacios_exteriores(api, crear):
    t = crear(cliente=" \tACME  Sur  ")
    assert t["cliente"] == "ACME  Sur"
    assert api.get("/tickets", params={"cliente": "ACME  Sur"}).json() == [t]
    assert api.get("/tickets", params={"cliente": "ACME Sur"}).json() == []


def test_r11_filtro_con_espacios(api, crear):
    t = crear()
    assert api.get("/tickets", params={"cliente": "\u00a0 ACME \t"}).json() == [t]
    assert api.get("/tickets", params={"cliente": " acme "}).json() == []


def test_r11_cliente_guardado_antes_del_recorte(api, crear):
    from app.db import conectar

    t = crear()
    with conectar() as db:
        db.execute("UPDATE tickets SET cliente = %s WHERE id = %s", ("\u00a0 ACME \t", t["id"]))
    assert [item["id"] for item in api.get("/tickets?cliente=ACME").json()] == [t["id"]]


def test_r12_filtros_invalidos(api):
    for filtro in ["estado=invalido", "prioridad=otra", "cliente=", "cliente=%20%20"]:
        assert api.get("/tickets?" + filtro).status_code == 422


def test_r13_privacidad(api, crear, datos, caplog):
    with caplog.at_level("INFO"):
        crear()
        error = api.post("/tickets", json=datos | {"nivel": 9})
    assert error.status_code == 422
    assert "ticket creado" in caplog.text
    for campo in ["nombre", "contacto"]:
        assert datos[campo] not in caplog.text + error.text


def test_r2_cliente_no_puede_imponer_estado(api, datos):
    r = api.post("/tickets", json=datos | {"estado": "cerrado"})
    assert r.status_code == 422
    assert api.get("/tickets").json() == []


def test_r8_formato_invalido(api):
    assert api.get("/tickets/id-invalido").status_code == 422


def test_r9_desempate_por_orden_de_alta(api, crear):
    from app.db import conectar

    primero, segundo = crear(), crear()
    with conectar() as db:
        db.execute("UPDATE tickets SET creado = statement_timestamp()")
    listado = api.get("/tickets").json()
    assert listado[0]["creado"] == listado[1]["creado"]
    assert [t["id"] for t in listado] == [segundo["id"], primero["id"]]


def test_r9_bandeja_web(api):
    pagina = api.get("/")
    assert pagina.status_code == 200
    assert "Nuevo ticket" in pagina.text
    for ruta in ("/ui/mesa.css", "/ui/mesa.js"):
        assert f'".{ruta}"' in pagina.text
        assert api.get(ruta).status_code == 200
