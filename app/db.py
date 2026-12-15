from pathlib import Path

import psycopg
from fastapi import HTTPException
from psycopg.rows import dict_row


def conectar():
    return psycopg.connect(row_factory=dict_row, connect_timeout=5)


def inicializar():
    with conectar() as db:
        db.execute("SELECT pg_advisory_xact_lock(8001)")
        db.execute("CREATE TABLE IF NOT EXISTS versiones (archivo text PRIMARY KEY)")
        for archivo in sorted(Path(__file__).with_name("sql").glob("*.sql")):
            nuevo = db.execute(
                "INSERT INTO versiones VALUES (%s) ON CONFLICT DO NOTHING RETURNING archivo",
                (archivo.name,),
            ).fetchone()
            if nuevo:
                db.execute(archivo.read_text(encoding="utf-8"))


def buscar(db, ticket_id, *, bloquear=False):
    sql = "SELECT * FROM tickets WHERE id = %s"
    if bloquear:
        sql += " FOR UPDATE"
    ticket = db.execute(sql, (ticket_id,)).fetchone()
    if not ticket:
        raise HTTPException(404, "Ticket inexistente")
    if bloquear and ticket["estado"] != "abierto":
        raise HTTPException(409, "Ticket cerrado")
    return ticket


def publico(ticket):
    return {k: v for k, v in ticket.items() if k != "orden"}
