import httpx
import pytest
from starlette.routing import Route

from cytokine_backend.main import create_app
from tests.helpers.environment import environment
from tests.unit.test_config import settings_from


def test_only_health_routes_are_available_at_foundation() -> None:
    app = create_app(settings_from(environment()))
    assert {route.path for route in app.routes if isinstance(route, Route)} == {
        "/health/live",
        "/health/ready",
    }
    assert app.router.redirect_slashes is False


@pytest.mark.anyio
async def test_unknown_api_never_accepts_work_or_redirects_to_spa() -> None:
    app = create_app(settings_from(environment()))
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        for path in ("/api/v1/chats", "/api/v1/chats/", "/api/unknown"):
            response = await client.post(path, json={"prompt": "secret-do-not-log"})
            assert response.status_code == 404
            assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"
            assert response.headers["cache-control"] == "no-store"
