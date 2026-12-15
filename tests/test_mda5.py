def test_r1_niveles(api, ruta):
    api.put(ruta + "/asignacion", json={"responsable": "Agente"})
    for esperado in [2, 3]:
        t = api.post(ruta + "/escalar").json()
        assert t["nivel"] == esperado and t["asignado"] == "Agente"


def test_r2_tope_y_cierre(api, ruta, crear):
    api.post(ruta + "/escalar")
    api.post(ruta + "/escalar")
    assert api.post(ruta + "/escalar").status_code == 409
    assert api.get(ruta).json()["nivel"] == 3
    otro = "/tickets/" + crear()["id"]
    api.post(otro + "/cerrar")
    assert api.post(otro + "/escalar").status_code == 409
    assert api.get(otro).json()["nivel"] == 1
