import anyio
import pytest
from sqlalchemy import text
from sqlalchemy.pool import AsyncAdaptedQueuePool

from cytokine_backend.persistence.database import database_now, session_factory, transaction
from tests.helpers.postgres import configured_url, disposable_database, disposable_url
from tests.helpers.processes import migrate


@pytest.mark.parametrize(
    "url,permission",
    [
        ("", "yes"),
        ("sqlite:///test.db", "yes"),
        ("postgresql+psycopg://test:test@db.example.com/cytokine_test_shared", "yes"),
        ("postgresql+psycopg://test:test@127.0.0.1/production", "yes"),
        ("postgresql+psycopg://test:test@127.0.0.1/cytokine_test_ok", "no"),
        ("postgresql+psycopg://test:test@127.0.0.1/cytokine_test_ok?host=prod", "yes"),
    ],
)
def test_unsafe_database_targets_fail(url: str, permission: str) -> None:
    with pytest.raises(ValueError):
        disposable_url(
            {"CYTOKINE_TEST_DATABASE_URL": url, "CYTOKINE_TEST_ALLOW_DISPOSABLE": permission}
        )


@pytest.mark.anyio
async def test_explicit_migration_and_real_rollback_connection_release() -> None:
    async with disposable_database(configured_url()) as db:
        async with db.engine.connect() as connection:
            assert await connection.scalar(text("SELECT to_regclass('alembic_version')")) is None
        await anyio.to_thread.run_sync(migrate, db.url.render_as_string(hide_password=False))
        async with db.engine.connect() as connection:
            assert await connection.scalar(text("SELECT version_num FROM alembic_version")) == (
                "0000_foundation"
            )
            assert (await connection.scalar(text("SHOW server_version"))).startswith("17.")
        factory = session_factory(db.engine)
        async with transaction(factory) as session:
            await session.execute(text("CREATE TABLE harness_values (value integer NOT NULL)"))
        with pytest.raises(ValueError, match="rollback"):
            async with transaction(factory) as session:
                await session.execute(text("INSERT INTO harness_values VALUES (1)"))
                raise ValueError("rollback")
        async with transaction(factory) as session:
            assert await session.scalar(text("SELECT count(*) FROM harness_values")) == 0
            before = await database_now(session)
            await session.execute(text("SELECT pg_sleep(0.01)"))
            assert await database_now(session) > before
        assert isinstance(db.engine.pool, AsyncAdaptedQueuePool)
        assert db.engine.pool.checkedout() == 0
        await anyio.sleep(0.01)
        assert db.engine.pool.checkedout() == 0
