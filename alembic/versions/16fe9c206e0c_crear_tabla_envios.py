"""crear tabla envios

Revision ID: 16fe9c206e0c
Revises: 691e66b0eb9f
Create Date: 2026-12-17 23:02:46.705225

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '16fe9c206e0c'
down_revision: Union[str, Sequence[str], None] = '691e66b0eb9f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('envios',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('notificacion_id', sa.Integer(), nullable=False),
    sa.Column('canal', sa.String(length=20), nullable=False),
    sa.Column('estado', sa.String(length=20), nullable=False),
    sa.Column('fecha', sa.DateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['notificacion_id'], ['notificaciones.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_envios_id'), 'envios', ['id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_envios_id'), table_name='envios')
    op.drop_table('envios')