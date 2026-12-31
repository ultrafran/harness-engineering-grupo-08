"""Asignaciones, respuestas y catálogo local de usuarios sintéticos."""
from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade():
    op.drop_constraint("sin_asignar", "tickets", type_="check")
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("contacto", sa.Text(), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_table(
        "respuestas",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("ticket_id", sa.Uuid(), sa.ForeignKey("tickets.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("autor_id", sa.Text(), nullable=False),
        sa.Column("texto", sa.Text(), nullable=False),
        sa.Column("registrada_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("clock_timestamp()")),
        sa.Column("secuencia", sa.BigInteger(), sa.Identity(), nullable=False, unique=True),
    )
    op.create_index("ix_respuestas_ticket_orden", "respuestas", ["ticket_id", "registrada_en", "secuencia"])


def downgrade():
    connection = op.get_bind()
    # Comprobar todo antes del primer DDL: no perder asignaciones, historia ni usuarios.
    populated = connection.scalar(sa.text("""SELECT
        EXISTS (SELECT 1 FROM tickets WHERE asignado IS NOT NULL)
        OR EXISTS (SELECT 1 FROM respuestas)
        OR EXISTS (SELECT 1 FROM usuarios)"""))
    if populated:
        raise RuntimeError("downgrade rechazado: existen datos de MDA-2")
    op.drop_index("ix_respuestas_ticket_orden", table_name="respuestas")
    op.drop_table("respuestas")
    op.drop_table("usuarios")
    op.create_check_constraint("sin_asignar", "tickets", "asignado IS NULL")
