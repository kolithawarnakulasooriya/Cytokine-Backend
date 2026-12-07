import httpx
import pytest

from tests.fixtures.provider_server import ProviderProbe, provider_app


@pytest.mark.anyio
async def test_controlled_http_stream_fragments_close_and_count_once() -> None:
    probe = ProviderProbe()
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=provider_app(probe=probe)), base_url="http://fixture"
    ) as client:
        response = await client.post("/v1/chat/completions", json={"model": "fixture-model"})
        missing_control = await client.post("/fault-control")
    assert response.status_code == 200 and "[DONE]" in response.text
    assert probe.calls == 1 and probe.closed_streams == 1
    assert missing_control.status_code == 404


@pytest.mark.anyio
async def test_provider_faults_are_explicit_and_test_only() -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=provider_app(mode="unavailable")),
        base_url="http://fixture",
    ) as client:
        response = await client.post("/v1/chat/completions", json={"model": "fixture-model"})
    assert response.status_code == 503
