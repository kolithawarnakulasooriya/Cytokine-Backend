import signal
import sys

import anyio
import httpx
import pytest
from sqlalchemy import text

from cytokine_backend.main import EXPECTED_REVISION
from cytokine_backend.persistence.database import revision_is_ready
from tests.helpers.environment import environment
from tests.helpers.postgres import configured_url, disposable_database
from tests.helpers.processes import migrate, process, unused_port, wait_for_http


@pytest.mark.anyio
async def test_empty_to_foundation_and_repeat_upgrade_then_real_process_http() -> None:
    async with disposable_database(configured_url()) as db:
        url = db.url.render_as_string(hide_password=False)
        await anyio.to_thread.run_sync(migrate, url, "base")
        assert not await revision_is_ready(db.engine, EXPECTED_REVISION)
        await anyio.to_thread.run_sync(migrate, url)
        assert await revision_is_ready(db.engine, EXPECTED_REVISION)
        await anyio.to_thread.run_sync(migrate, url, EXPECTED_REVISION)
        await anyio.to_thread.run_sync(migrate, url)
        async with db.engine.connect() as connection:
            assert list(
                (
                    await connection.execute(text("SELECT version_num FROM alembic_version"))
                ).scalars()
            ) == [EXPECTED_REVISION]
        port = unused_port()
        values = environment(CYTOKINE_DATABASE_URL=url)
        with process(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "cytokine_backend.main:create_app",
                "--factory",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--no-access-log",
            ],
            values,
        ) as child:
            origin = f"http://127.0.0.1:{port}"
            await anyio.to_thread.run_sync(wait_for_http, origin + "/health/ready", child)
            async with httpx.AsyncClient(base_url=origin, trust_env=False, timeout=2) as client:
                live = await client.get("/health/live")
                assert live.status_code == 200 and live.headers["cache-control"] == "no-store"
                response = await client.post("/api/v1/chats", json={"model_id": "unimplemented"})
                assert response.status_code == 404
                assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
                assert (await client.get("/health/ready/")).status_code == 404
        # Uvicorn restores/re-raises SIGTERM after lifespan shutdown on POSIX.
        # A forced SIGKILL from the helper's timeout must never satisfy this check.
        assert child.returncode in (0, -signal.SIGTERM)


@pytest.mark.anyio
async def test_unsafe_settings_cannot_start_an_api_process() -> None:
    values = environment(CYTOKINE_ENV="production", CYTOKINE_BIND_HOST="0.0.0.0")
    with process(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "cytokine_backend.main:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            str(unused_port()),
            "--no-access-log",
        ],
        values,
    ) as child:
        code = await anyio.to_thread.run_sync(lambda: child.wait(timeout=10))
        assert code != 0
