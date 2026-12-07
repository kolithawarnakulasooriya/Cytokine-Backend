"""Explicit migrations only. No credentials are placed in Alembic's log/config."""

import asyncio
import os
from pathlib import Path

from alembic import context
from dotenv import dotenv_values
from sqlalchemy import Connection

from cytokine_backend.persistence.database import Base, create_database_engine, database_url

target_metadata = Base.metadata
LOCAL_ENV = dotenv_values(Path(__file__).resolve().parents[1] / ".env")


def run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        transaction_per_migration=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def online() -> None:
    value = os.environ.get("CYTOKINE_DATABASE_URL") or LOCAL_ENV.get("CYTOKINE_DATABASE_URL") or ""
    url = database_url(value)
    engine = create_database_engine(url, pool_size=1)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(run_migrations)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Offline migration is disabled; select a deliberate PostgreSQL target.")
else:
    asyncio.run(online())
