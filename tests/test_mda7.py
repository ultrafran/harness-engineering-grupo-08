from app.db import conectar


def test_r1_abiertos(api, crear):
    assert api.get("/reportes").json()["abiertos"] == {"1": 0, "2": 0, "3": 0}
    crear()
    api.post("/tickets/" + crear()["id"] + "/escalar")
    api.post("/tickets/" + crear()["id"] + "/cerrar")
    assert api.get("/reportes").json()["abiertos"] == {"1": 1, "2": 1, "3": 0}
    ruta = "/tickets/" + crear()["id"]
    for nivel in (2, 3):
        assert api.post(ruta + "/escalar").json()["nivel"] == nivel
    assert api.get("/reportes").json()["abiertos"] == {"1": 1, "2": 1, "3": 1}
    assert api.post(ruta + "/cerrar").status_code == 200
    assert api.get("/reportes").json()["abiertos"] == {"1": 1, "2": 1, "3": 0}


def test_r2_denominadores(api, ruta, crear):
    assert api.get("/reportes").json()["respuesta"]["porcentaje"] is None
    crear()
    api.put(ruta + "/asignacion", json={"responsable": "A"})
    api.post(ruta + "/respuestas", json={"texto": "Hola"})
    api.post(ruta + "/cerrar")
    api.post("/tickets/" + crear()["id"] + "/cerrar")
    r = api.get("/reportes").json()
    assert r["respuesta"] == dict(cumplidos=1, incumplidos=1, pendientes=1, porcentaje=50)
    assert r["resolucion"] == dict(cumplidos=2, incumplidos=0, pendientes=1, porcentaje=100)


def test_r3_reporte_al_dia(api, ruta):
    with conectar() as db:
        db.execute("UPDATE tickets SET creado = now() - interval '25 hours'")
    r = api.get("/reportes").json()
    for clave in ["respuesta", "resolucion"]:
        assert r[clave] == dict(cumplidos=0, incumplidos=1, pendientes=0, porcentaje=0)
    assert api.get(ruta).json()["nivel"] == 1
    assert api.post(ruta + "/cerrar").status_code == 200
    cerrado = api.get("/reportes").json()
    assert cerrado["abiertos"] == {"1": 0, "2": 0, "3": 0}
    for clave in ["respuesta", "resolucion"]:
        assert cerrado[clave] == r[clave]
