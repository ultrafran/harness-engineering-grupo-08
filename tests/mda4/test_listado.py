from datetime import datetime, timedelta

import pytest


def test_r5_orden_por_creacion(client, insertar_ticket):
    inicio = datetime.fromisoformat("2026-01-01T12:00Z")
    ids = [
        insertar_ticket(inicio, prioridad="urgente"),
        insertar_ticket(inicio + timedelta(minutes=1), prioridad="baja"),
        insertar_ticket(inicio + timedelta(minutes=2), prioridad="alta"),
        insertar_ticket(inicio + timedelta(minutes=2), prioridad="media"),
    ]
    assert [ticket["id"] for ticket in client.get("/tickets").json()] == ids[::-1]


@pytest.mark.parametrize("filtros,indices", [
    ({}, [2, 1, 0]),
    ({"estado": "abierto"}, [2, 1, 0]),
    ({"cliente": "ACME"}, [2, 0]),
    ({"prioridad": "alta"}, [1, 0]),
    ({"estado": "abierto", "cliente": "ACME", "prioridad": "alta"}, [0]),
    ({"prioridad": "urgente"}, []),
])
def test_r8_listado_coincide_con_detalle(client, insertar_ticket, filtros, indices):
    inicio = datetime.fromisoformat("2026-01-01T12:00Z")
    ids = [
        insertar_ticket(inicio, cliente="ACME", prioridad="alta"),
        insertar_ticket(inicio + timedelta(hours=1), cliente="Beta", prioridad="alta"),
        insertar_ticket(inicio + timedelta(hours=2), cliente="ACME", prioridad="baja"),
    ]
    response = client.get("/tickets", params=filtros)
    assert response.status_code == 200
    assert response.json() == [client.get(f"/tickets/{ids[i]}").json() for i in indices]


def test_r9_utc_en_todas_las_respuestas(client, datos, insertar_ticket):
    anterior = insertar_ticket(datetime.fromisoformat("2020-01-01T01:00:00+05:30"))
    alta = client.post("/tickets", json=datos).json()
    detalles = [client.get(f"/tickets/{identifier}").json() for identifier in [anterior, alta["id"]]]
    listado = client.get("/tickets").json()
    assert listado == detalles[::-1]
    for ticket in [alta, *detalles, *listado]:
        for campo in ("vence_primera_respuesta_en", "vence_resolucion_en"):
            assert datetime.fromisoformat(ticket[campo]).utcoffset() == timedelta(0)
