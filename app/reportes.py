from .db import conectar


def indicador(total, cumplidos, incumplidos):
    evaluables = cumplidos + incumplidos
    return {
        "cumplidos": cumplidos,
        "incumplidos": incumplidos,
        "pendientes": total - evaluables,
        "porcentaje": round(100 * cumplidos / evaluables, 2) if evaluables else None,
    }


def resumen():
    with conectar() as db:
        r = db.execute("""
            SELECT count(*) AS total,
              count(*) FILTER (WHERE cerrado IS NULL AND nivel = 1) AS uno,
              count(*) FILTER (WHERE cerrado IS NULL AND nivel = 2) AS dos,
              count(*) FILTER (WHERE cerrado IS NULL AND nivel = 3) AS tres,
              count(*) FILTER (WHERE primera_respuesta <= vence_respuesta) AS respondidos,
              count(*) FILTER (WHERE primera_respuesta > vence_respuesta OR
                (primera_respuesta IS NULL AND (cerrado IS NOT NULL OR now() > vence_respuesta))
              ) AS sin_respuesta,
              count(*) FILTER (WHERE cerrado <= vence_resolucion) AS resueltos,
              count(*) FILTER (WHERE coalesce(cerrado, now()) > vence_resolucion) AS sin_resolver
            FROM tickets
        """).fetchone()
    return {
        "abiertos": {"1": r["uno"], "2": r["dos"], "3": r["tres"]},
        "respuesta": indicador(r["total"], r["respondidos"], r["sin_respuesta"]),
        "resolucion": indicador(r["total"], r["resueltos"], r["sin_resolver"]),
    }
