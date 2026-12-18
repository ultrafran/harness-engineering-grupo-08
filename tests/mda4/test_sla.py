from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.sla import vencimientos


@pytest.mark.parametrize("prioridad,minutos", [
    ("urgente", 15), ("alta", 60), ("media", 240), ("baja", 1440),
])
def test_r1_plazo_primera_respuesta(prioridad, minutos):
    inicio = datetime(2026, 1, 1, tzinfo=UTC)
    assert vencimientos(prioridad, inicio).primera_respuesta - inicio == timedelta(minutes=minutos)


@pytest.mark.parametrize("prioridad,minutos", [
    ("urgente", 240), ("alta", 480), ("media", 4320), ("baja", 7200),
])
def test_r2_plazo_resolucion(prioridad, minutos):
    inicio = datetime(2026, 1, 1, tzinfo=UTC)
    assert vencimientos(prioridad, inicio).resolucion - inicio == timedelta(minutes=minutos)


@pytest.mark.parametrize("inicio,primera,resolucion", [
    (datetime(2026, 12, 18, 22, 30, tzinfo=UTC), "2026-12-18T23:30Z", "2026-12-19T06:30Z"),
    (datetime(2026, 12, 31, 23, 30, 0, 123456, UTC),
     "2027-01-01T00:30:00.123456Z", "2027-01-01T07:30:00.123456Z"),
    (datetime(2026, 11, 1, 1, 30, tzinfo=ZoneInfo("America/New_York")),
     "2026-11-01T06:30Z", "2026-11-01T13:30Z"),
])
def test_r6_tiempo_continuo(inicio, primera, resolucion):
    plazos = vencimientos("alta", inicio)
    assert plazos.primera_respuesta == datetime.fromisoformat(primera)
    assert plazos.resolucion == datetime.fromisoformat(resolucion)
    assert plazos.primera_respuesta.tzinfo == plazos.resolucion.tzinfo == UTC


def test_rechaza_datos_invalidos():
    with pytest.raises(ValueError):
        vencimientos("alta", datetime(2026, 1, 1))
    with pytest.raises(ValueError):
        vencimientos("otra", datetime(2026, 1, 1, tzinfo=UTC))
