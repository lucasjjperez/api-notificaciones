
"""agregar password_hash a usuarios

Revision ID: aa7fd7e2ff4a
Revises: 033cdb4c8da5
Create Date: 2026-12-14 23:07:55.571272
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aa7fd7e2ff4a'
down_revision: Union[str, Sequence[str], None] = '033cdb4c8da5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'usuarios',
        sa.Column('password_hash', sa.String(length=255), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('usuarios', 'password_hash')
