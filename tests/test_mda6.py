from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

from app.db import conectar
from app.sla import revisar


def vencido(ruta, horas):
    with conectar() as db:
        db.execute("UPDATE tickets SET creado = now() - make_interval(hours => %s) WHERE id = %s",
                   (horas, ruta.split("/")[-1]))


def test_r1_limite_y_respuesta(api, ruta):
    t = api.get(ruta).json()
    limite = datetime.fromisoformat(t["vence_respuesta"])
    assert revisar(limite - timedelta(seconds=1)) == 0
    assert revisar(limite) == 0
    api.put(ruta + "/asignacion", json={"responsable": "A"})
    api.post(ruta + "/respuestas", json={"texto": "Listo"})
    assert revisar(limite + timedelta(seconds=1)) == 0


def test_r2_respuesta_tardia(api, ruta):
    vencido(ruta, 5)
    api.put(ruta + "/asignacion", json={"responsable": "A"})
    api.post(ruta + "/respuestas", json={"texto": "Revisando"})
    assert api.post("/sla/revisar").json() == {"actualizados": 1}
    t = api.get(ruta).json()
    assert t["respuesta_vencida"] and not t["resolucion_vencida"]
    assert t["nivel"] == 2


def test_r3_segundo_plazo(api, ruta):
    t = api.get(ruta).json()
    assert revisar(datetime.fromisoformat(t["vence_respuesta"]) + timedelta(seconds=1)) == 1
    assert revisar(datetime.fromisoformat(t["vence_resolucion"])) == 0
    assert revisar(datetime.fromisoformat(t["vence_resolucion"]) + timedelta(seconds=1)) == 1
    final = api.get(ruta).json()
    assert final["resolucion_vencida"] and final["nivel"] == 3


def test_r4_simultaneos_y_tope(api, ruta, crear):
    otra = "/tickets/" + crear()["id"]
    api.post(otra + "/escalar")
    api.post(otra + "/escalar")
    for path in (ruta, otra):
        vencido(path, 25)
    assert revisar() == 2
    for path, nivel in [(ruta, 2), (otra, 3)]:
        t = api.get(path).json()
        assert t["nivel"] == nivel
        assert t["respuesta_vencida"] and t["resolucion_vencida"]


def test_r5_idempotencia(api, ruta):
    vencido(ruta, 6)
    with ThreadPoolExecutor(max_workers=2) as pool:
        resultados = list(pool.map(lambda _: revisar(), range(2)))
    assert sorted(resultados) == [0, 1]
    assert revisar() == 0
    assert api.get(ruta).json()["nivel"] == 2


def test_r6_cerrado(api, ruta):
    vencido(ruta, 30)
    t = api.post(ruta + "/cerrar").json()
    assert t["respuesta_vencida"] and t["resolucion_vencida"]
    assert revisar() == 0
    assert api.get(ruta).json()["nivel"] == 1


def test_reloj_reintenta(monkeypatch, api, ruta):
    import asyncio
    from threading import Event

    import psycopg
    from app import sla

    vencido(ruta, 5)
    terminado = Event()
    llamadas = []

    def intermitente():
        llamadas.append(1)
        if len(llamadas) == 1:
            raise psycopg.OperationalError()
        revisar()
        terminado.set()

    async def simular():
        tarea = asyncio.create_task(sla.periodico(0.01))
        try:
            assert await asyncio.to_thread(terminado.wait, 5)
        finally:
            tarea.cancel()
            await asyncio.gather(tarea, return_exceptions=True)

    monkeypatch.setattr(sla, "revisar", intermitente)
    asyncio.run(simular())
    assert api.get(ruta).json()["nivel"] == 2


def test_r5_flujo_completo_desde_api(api, ruta):
    """El reloj se prepara en la base aislada. Todo el flujo de negocio pasa por HTTP."""
    vencido(ruta, 5)
    assert api.post("/sla/revisar").json() == {"actualizados": 1}
    assert api.post("/sla/revisar").json() == {"actualizados": 0}
    assert api.get("/reportes").json()["abiertos"] == {"1": 0, "2": 1, "3": 0}
    assert api.put(ruta + "/asignacion", json={"responsable": "Turno B"}).status_code == 200
    assert api.post(ruta + "/respuestas", json={"texto": "Resuelto"}).status_code == 201
    t = api.post(ruta + "/cerrar").json()
    assert t["nivel"] == 2 and t["estado"] == "cerrado"
    assert t["respuesta_vencida"] and not t["resolucion_vencida"]
    assert t["nombre"] is None and t["contacto"] is None
    assert api.post("/sla/revisar").json() == {"actualizados": 0}
    reporte = api.get("/reportes").json()
    assert reporte["abiertos"] == {"1": 0, "2": 0, "3": 0}
    assert reporte["respuesta"]["porcentaje"] == 0
    assert reporte["resolucion"]["porcentaje"] == 100
