"""Crear tickets; revisión independiente del modelo de aplicación."""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "tickets",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("cliente", sa.Text(), nullable=False),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("contacto", sa.Text(), nullable=False),
        sa.Column("categoria", sa.Text(), nullable=False),
        sa.Column("prioridad", sa.Text(), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), server_default="abierto", nullable=False),
        sa.Column("nivel", sa.Integer(), server_default="1", nullable=False),
        sa.Column("asignado", sa.Text(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("clock_timestamp()"), nullable=False),
        sa.Column("secuencia", sa.BigInteger(), sa.Identity(), nullable=False, unique=True),
        sa.CheckConstraint("prioridad IN ('baja', 'media', 'alta', 'urgente')", name="prioridad_valida"),
        sa.CheckConstraint("estado = 'abierto'", name="estado_inicial"),
        sa.CheckConstraint("nivel = 1", name="nivel_inicial"),
        sa.CheckConstraint("asignado IS NULL", name="sin_asignar"),
    )


def downgrade():
    op.drop_table("tickets")
