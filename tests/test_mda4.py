from datetime import datetime, timedelta

import pytest


@pytest.mark.parametrize("prioridad,primera,total", [
    ("baja", 24, 72), ("media", 8, 48), ("alta", 4, 24), ("urgente", 1, 4),
])
def test_r1_vencimientos(crear, prioridad, primera, total):
    t = crear(prioridad=prioridad)
    inicio = datetime.fromisoformat(t["creado"])
    for campo, horas in [("vence_respuesta", primera), ("vence_resolucion", total)]:
        assert datetime.fromisoformat(t[campo]) == inicio + timedelta(hours=horas)


def test_r2_estables(api, ruta):
    antes = api.get(ruta).json()
    plazos = ("vence_respuesta", "vence_resolucion")
    for nombre in ("A", "B"):
        cambio = api.put(ruta + "/asignacion", json={"responsable": nombre})
        assert cambio.status_code == 200
        assert cambio.json()["asignado"] == nombre
        for campo in plazos:
            assert cambio.json()[campo] == antes[campo]
    respuesta = api.post(ruta + "/respuestas", json={"texto": "Revisando"})
    assert respuesta.status_code == 201
    for campo in plazos:
        assert respuesta.json()[campo] == antes[campo]
