"""Foundation migration: establish an explicit schema revision before feature tables."""

revision = "0000_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Alembic owns the version table. Identity and business tables require later tasks.
    pass


def downgrade() -> None:
    pass
