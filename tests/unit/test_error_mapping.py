import httpx
import pytest
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

from cytokine_backend.api.errors import install_error_handlers


class Input(BaseModel):
    model_config = ConfigDict(strict=True)
    version: int


def error_app() -> FastAPI:
    app = FastAPI()
    install_error_handlers(app)

    @app.post("/api/v1/input")
    async def accept(payload: Input) -> dict[str, bool]:
        return {"accepted": True}

    @app.get("/api/v1/fault")
    async def fault() -> None:
        raise RuntimeError("provider-secret-prompt-transcript")

    return app


@pytest.mark.anyio
@pytest.mark.parametrize(
    "path,status,code",
    [
        ("/api/v1/missing", 404, "RESOURCE_NOT_FOUND"),
        ("/api/v1/fault", 503, "SERVICE_UNAVAILABLE"),
    ],
)
async def test_errors_use_safe_contract_envelope(path: str, status: int, code: str) -> None:
    transport = httpx.ASGITransport(app=error_app(), raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(path)
    assert response.status_code == status
    error = response.json()["error"]
    assert error["code"] == code and error["request_id"]
    assert isinstance(error["retryable"], bool)
    assert "provider-secret" not in response.text and "detail" not in response.json()


@pytest.mark.anyio
async def test_validation_never_returns_secret_input() -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=error_app()), base_url="http://test"
    ) as client:
        response = await client.post("/api/v1/input", json={"version": "password-do-not-return"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert "password-do-not-return" not in response.text
