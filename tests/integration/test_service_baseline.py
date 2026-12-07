import anyio
import httpx
import pytest
from sqlalchemy import text

from cytokine_backend.main import create_app
from tests.helpers.environment import environment
from tests.helpers.postgres import configured_url, disposable_database
from tests.helpers.processes import migrate
from tests.unit.test_config import settings_from


@pytest.mark.anyio
async def test_startup_rejects_unmigrated_database_and_readiness_tracks_revision() -> None:
    async with disposable_database(configured_url()) as db:
        settings = settings_from(
            environment(
                CYTOKINE_DATABASE_URL=db.url.render_as_string(hide_password=False),
            )
        )
        app = create_app(settings)
        with pytest.raises(RuntimeError, match="Database is not ready"):
            async with app.router.lifespan_context(app):
                pass
        await anyio.to_thread.run_sync(migrate, db.url.render_as_string(hide_password=False))
        app = create_app(settings)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as client:
                for path in ("/health/live", "/health/ready"):
                    response = await client.get(path)
                    assert response.status_code == 200
                    assert response.headers["cache-control"] == "no-store"
                    assert response.headers["x-request-id"]
                missing = await client.get("/api/v1/unfinished/")
                assert missing.status_code == 404 and "detail" not in missing.json()
                assert missing.json()["error"]["request_id"] == missing.headers["x-request-id"]
                async with db.engine.begin() as connection:
                    await connection.execute(
                        text("UPDATE alembic_version SET version_num = 'unexpected_revision'")
                    )
                unavailable = await client.get("/health/ready")
                assert unavailable.status_code == 503
                assert unavailable.json() == {"status": "unavailable"}
                assert (await client.get("/health/live")).status_code == 200
            assert not app.state.http.is_closed
        assert app.state.http.is_closed


@pytest.mark.anyio
async def test_production_refuses_superuser_database_role() -> None:
    async with disposable_database(configured_url()) as db:
        await anyio.to_thread.run_sync(migrate, db.url.render_as_string(hide_password=False))
        settings = settings_from(
            environment(
                CYTOKINE_DATABASE_URL=db.url.render_as_string(hide_password=False),
                CYTOKINE_ENV="production",
                CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE="false",
                CYTOKINE_ALLOWED_ORIGINS="https://app.example.org",
                CYTOKINE_BIND_HOST="0.0.0.0",
            )
        )
        app = create_app(settings)
        with pytest.raises(RuntimeError, match="least-privileged"):
            async with app.router.lifespan_context(app):
                pass
        assert app.state.http.is_closed
