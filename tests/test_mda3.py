def test_r1_anonimizar(api, ruta):
    assert api.put(ruta + "/asignacion", json={"responsable": "A"}).status_code == 200
    assert api.post(ruta + "/respuestas", json={"texto": "Listo"}).status_code == 201
    antes = api.get(ruta).json()
    cierre = api.post(ruta + "/cerrar")
    assert cierre.status_code == 200
    t = api.get(ruta).json()
    assert cierre.json() == t
    assert t["estado"] == "cerrado" and t["cerrado"]
    assert t["nombre"] is None and t["contacto"] is None
    for clave in ("cliente", "descripcion", "id", "creado", "asignado", "respuestas", "primera_respuesta"):
        assert t[clave] == antes[clave]


def test_r2_inmutable(api, ruta):
    assert api.put(ruta + "/asignacion", json={"responsable": "B"}).status_code == 200
    cerrado = api.post(ruta + "/cerrar").json()
    assert cerrado["estado"] == "cerrado" and cerrado["asignado"] == "B"
    assert api.post(ruta + "/cerrar").status_code == 409
    assert api.post(ruta + "/respuestas", json={"texto": "Hola"}).status_code == 409
    assert api.put(ruta + "/asignacion", json={"responsable": "A"}).status_code == 409
    assert api.get(ruta).json() == cerrado


def test_r3_listado(api, ruta):
    t = api.post(ruta + "/cerrar").json()
    assert api.get("/tickets?estado=cerrado").json() == [t]
    assert api.get("/tickets?estado=abierto").json() == []
