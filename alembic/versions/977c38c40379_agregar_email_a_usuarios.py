
"""agregar email a usuarios

Revision ID: 977c38c40379
Revises: aa7fd7e2ff4a
Create Date: 2026-12-14 23:30:44.334352
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '977c38c40379'
down_revision: Union[str, Sequence[str], None] = 'aa7fd7e2ff4a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'usuarios',
        sa.Column('email', sa.String(length=255), nullable=True)
    )

    op.create_unique_constraint(
        'uq_usuarios_email',
        'usuarios',
        ['email']
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        'uq_usuarios_email',
        'usuarios',
        type_='unique'
    )

    op.drop_column('usuarios', 'email')
