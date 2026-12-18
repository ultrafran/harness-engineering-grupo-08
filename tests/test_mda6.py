from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from time import monotonic, sleep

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
    assert api.put(ruta + "/asignacion", json={"responsable": "A"}).status_code == 200
    respuesta = api.post(ruta + "/respuestas", json={"texto": "Revisando"})
    assert respuesta.status_code == 201
    antes = respuesta.json()
    assert datetime.fromisoformat(antes["primera_respuesta"]) > datetime.fromisoformat(antes["vence_respuesta"])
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
        # Retener la fila hasta observar ambas escrituras en espera en PostgreSQL.
        # Liberarla antes de esperar los resultados, incluso si falla la aserción.
        with conectar() as db:
            db.execute("SELECT id FROM tickets WHERE id = %s FOR UPDATE", (ruta.split("/")[-1],))
            revisores = [pool.submit(revisar) for _ in range(2)]
            limite = monotonic() + 5
            while True:
                esperando = db.execute("""
                    SELECT count(DISTINCT pid) AS cantidad FROM pg_locks
                    WHERE relation = 'tickets'::regclass AND mode = 'RowExclusiveLock'
                      AND pid <> pg_backend_pid() AND cardinality(pg_blocking_pids(pid)) > 0
                """).fetchone()["cantidad"]
                if esperando == 2:
                    break
                assert monotonic() < limite, f"Solo {esperando} revisores en espera"
                sleep(0.01)
        resultados = [futuro.result(timeout=5) for futuro in revisores]
    assert sorted(resultados) == [0, 1]
    assert revisar() == 0
    t = api.get(ruta).json()
    assert t["nivel"] == 2 and t["respuesta_vencida"] and not t["resolucion_vencida"]


def test_r6_cerrado(api, ruta):
    vencido(ruta, 30)
    t = api.post(ruta + "/cerrar").json()
    assert t["respuesta_vencida"] and t["resolucion_vencida"]
    assert revisar() == 0
    assert api.get(ruta).json()["nivel"] == 1


def test_reloj_reintenta(monkeypatch, api, ruta):
    from threading import Event

    import psycopg
    from fastapi.testclient import TestClient
    from app import main, sla

    vencido(ruta, 5)
    terminado = Event()
    llamadas = []

    def intermitente():
        llamadas.append(1)
        if len(llamadas) == 1:
            raise psycopg.OperationalError()
        revisar()
        terminado.set()

    monkeypatch.setattr(sla, "revisar", intermitente)
    monkeypatch.setattr(main, "periodico", lambda: sla.periodico(0.01))
    with TestClient(main.app):
        assert terminado.wait(5), "La API no inició o no reintentó la revisión automática"
    assert len(llamadas) >= 2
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
