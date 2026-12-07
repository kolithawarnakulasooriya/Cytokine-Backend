from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from pydantic import ValidationError
from sqlalchemy import text
from starlette.responses import JSONResponse

from cytokine_backend.api.errors import install_error_handlers
from cytokine_backend.api.middleware import PrivateResponseMiddleware
from cytokine_backend.config import Settings
from cytokine_backend.logging import configure_logging
from cytokine_backend.persistence.database import create_database_engine, revision_is_ready

EXPECTED_REVISION = "0000_foundation"


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()
    try:
        config = settings or Settings()
    except ValidationError, ValueError:
        raise RuntimeError(
            "Unsafe or missing Cytokine settings; inspect configuration names locally"
        ) from None

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_database_engine(
            config.database_url.get_secret_value(),
            pool_size=config.database_pool_size,
            pool_timeout=config.database_pool_timeout_seconds,
            statement_timeout_ms=config.database_statement_timeout_ms,
            lock_timeout_ms=config.database_lock_timeout_ms,
        )
        client = httpx.AsyncClient(
            timeout=httpx.Timeout(
                config.http_read_timeout_seconds, connect=config.http_connect_timeout_seconds
            ),
            limits=httpx.Limits(
                max_connections=config.http_max_connections,
                max_keepalive_connections=config.http_max_connections,
            ),
            follow_redirects=False,
            trust_env=False,
        )
        app.state.database = engine
        app.state.http = client
        app.state.settings = config
        try:
            if not await revision_is_ready(engine, EXPECTED_REVISION):
                raise RuntimeError("Database is not ready; run the explicit reviewed migrations")
            if config.env == "production":
                async with engine.connect() as connection:
                    unsafe_role = await connection.scalar(
                        text(
                            "SELECT rolsuper OR rolcreatedb OR rolcreaterole FROM pg_roles "
                            "WHERE rolname = current_user"
                        )
                    )
                    if unsafe_role is not False:
                        raise RuntimeError("Production database role must be least-privileged")
            yield
        finally:
            await client.aclose()
            await engine.dispose()

    app = FastAPI(
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        redirect_slashes=False,
    )
    app.add_middleware(PrivateResponseMiddleware)
    install_error_handlers(app)

    @app.get("/health/live", include_in_schema=False)
    async def live() -> dict[str, str]:
        return {"status": "live"}

    @app.get("/health/ready")
    async def ready() -> JSONResponse:
        engine = getattr(app.state, "database", None)
        ready = engine is not None and await revision_is_ready(engine, EXPECTED_REVISION)
        return JSONResponse(
            {"status": "ready" if ready else "unavailable"}, status_code=200 if ready else 503
        )

    return app
