"""agregar canal a notificaciones

Revision ID: 691e66b0eb9f
Revises: 977c38c40379
Create Date: 2026-12-15 19:38:52.703026

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '691e66b0eb9f'
down_revision: Union[str, Sequence[str], None] = '977c38c40379'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('notificaciones', sa.Column('canal', sa.String(length=20), server_default='email', nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('notificaciones', 'canal')