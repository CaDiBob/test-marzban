"""Create XRAY admin if not exists.

Revision ID: 6b3a9e7d3a9f
Revises: 2b231de97dc3
Create Date: 2025-08-08 12:31:04.59327
"""

import os
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa

from app.models.admin import AdminCreate

# --- Alembic identifiers ---
revision = "6b3a9e7d3a9f"
down_revision = "2b231de97dc3"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    metadata = sa.MetaData()
    metadata.bind = bind

    admins = sa.Table("admins", metadata, autoload_with=bind)

    username = os.environ.get("ALEMBIC_XRAY_USERNAME", "XRAY")
    raw_password = os.environ.get("ALEMBIC_XRAY_PASSWORD", "XRAY-SECRET-PASSWORD")


    existing = bind.execute(
        sa.select(admins.c.id).where(admins.c.username == username)
    ).first()

    if existing:
        return

    admin_data = AdminCreate(
        username=username,
        password=raw_password,
        is_sudo=True,
        telegram_id=None,
        discord_webhook=None,
    )
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)

    insert_stmt = admins.insert().values(
        username=username,
        hashed_password=admin_data.hashed_password,
        is_sudo=True,
        created_at=now_utc,
        password_reset_at=None,
        telegram_id=None,
        discord_webhook=None,
        users_usage=0,
    )

    bind.execute(insert_stmt)


def downgrade():
    bind = op.get_bind()
    metadata = sa.MetaData()
    metadata.bind = bind
    admins = sa.Table("admins", metadata, autoload_with=bind)

    username = os.environ.get("ALEMBIC_XRAY_USERNAME", "XRAY")

    bind.execute(sa.delete(admins).where(admins.c.username == username))