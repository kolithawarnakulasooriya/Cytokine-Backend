"""Fail-closed loopback PostgreSQL harness; creates/drops only its own random DBs."""

import os
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import text
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncEngine

from cytokine_backend.persistence.database import create_database_engine, database_url
from tests.helpers.environment import unique_name

ROOT = Path(__file__).resolve().parents[2]


def disposable_url(values: Mapping[str, str | None]) -> URL:
    if values.get("CYTOKINE_TEST_ALLOW_DISPOSABLE") != "yes":
        raise ValueError("Explicit disposable database permission is required")
    url = database_url(values.get("CYTOKINE_TEST_DATABASE_URL") or "")
    if (
        url.host not in {"127.0.0.1", "localhost", "::1"}
        or not url.database
        or not url.database.startswith("cytokine_test_")
        or url.query
    ):
        raise ValueError("Tests require a loopback cytokine_test_ database without URL overrides")
    return url


def configured_url() -> URL:
    values = dotenv_values(ROOT / ".env") | dict(os.environ)
    return disposable_url(values)


@dataclass
class Database:
    url: URL
    engine: AsyncEngine


@asynccontextmanager
async def disposable_database(url: URL) -> AsyncIterator[Database]:
    # Revalidate even if the caller supplied a parsed URL.
    disposable_url(
        {
            "CYTOKINE_TEST_ALLOW_DISPOSABLE": "yes",
            "CYTOKINE_TEST_DATABASE_URL": url.render_as_string(hide_password=False),
        }
    )
    name = unique_name()
    admin = create_database_engine(url, pool_size=1).execution_options(isolation_level="AUTOCOMMIT")
    created = False
    engine = create_database_engine(url.set(database=name), pool_size=2)
    try:
        async with admin.connect() as connection:
            await connection.execute(text(f'CREATE DATABASE "{name}"'))
        created = True
        yield Database(url.set(database=name), engine)
    finally:
        await engine.dispose()
        if created:
            async with admin.connect() as connection:
                await connection.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        await admin.dispose()
