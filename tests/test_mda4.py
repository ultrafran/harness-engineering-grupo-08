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
    api.put(ruta + "/asignacion", json={"responsable": "A"})
    t = api.post(ruta + "/respuestas", json={"texto": "Revisando"}).json()
    for campo in ("vence_respuesta", "vence_resolucion"):
        assert t[campo] == antes[campo]
