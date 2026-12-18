from datetime import datetime


def test_r1_asignacion(api, ruta):
    for nombre in ["Soporte A", "Soporte B"]:
        t = api.put(ruta + "/asignacion", json={"responsable": nombre})
        assert t.json()["asignado"] == nombre
    assert api.put(ruta + "/asignacion", json={"responsable": " "}).status_code == 422


def test_r2_historial(api, ruta):
    for nombre in ["A", "B"]:
        api.put(ruta + "/asignacion", json={"responsable": nombre})
        assert api.post(ruta + "/respuestas", json={"texto": "Hola " + nombre}).status_code == 201
    t = api.get(ruta).json()
    assert [r["autor"] for r in t["respuestas"]] == ["A", "B"]
    assert t["respuestas"][1]["texto"] == "Hola B"
    assert datetime.fromisoformat(t["primera_respuesta"]) == datetime.fromisoformat(
        t["respuestas"][0]["fecha"]
    )


def test_r3_sin_responsable(api, ruta):
    assert api.post(ruta + "/respuestas", json={"texto": "Hola"}).status_code == 409
    assert api.put(ruta + "/asignacion", json={"responsable": "A"}).status_code == 200
    assert api.post(ruta + "/respuestas", json={"texto": " "}).status_code == 422
    t = api.get(ruta).json()
    assert t["respuestas"] == [] and t["primera_respuesta"] is None
