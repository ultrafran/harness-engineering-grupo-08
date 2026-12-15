def test_r1_anonimizar(api, ruta):
    antes = api.get(ruta).json()
    assert api.post(ruta + "/cerrar").status_code == 200
    t = api.get(ruta).json()
    assert t["estado"] == "cerrado" and t["cerrado"]
    assert t["nombre"] is None and t["contacto"] is None
    for clave in ("cliente", "descripcion", "id", "creado"):
        assert t[clave] == antes[clave]


def test_r2_inmutable(api, ruta):
    api.post(ruta + "/cerrar")
    assert api.post(ruta + "/cerrar").status_code == 409
    assert api.post(ruta + "/respuestas", json={"texto": "Hola"}).status_code == 409
    assert api.put(ruta + "/asignacion", json={"responsable": "A"}).status_code == 409


def test_r3_listado(api, ruta):
    t = api.post(ruta + "/cerrar").json()
    assert api.get("/tickets?estado=cerrado").json() == [t]
    assert api.get("/tickets?estado=abierto").json() == []
