"""Controlled OpenAI-compatible HTTP fixture, exclusively inside the tests package.

Fault behavior is construction-only. No HTTP control/admin endpoint exists and
the application package cannot select this fixture through runtime settings.
"""

import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse


@dataclass
class ProviderProbe:
    calls: int = 0
    closed_streams: int = 0


def provider_app(
    *,
    chunks: tuple[str, ...] = ("fixture ", "answer"),
    mode: Literal["normal", "unavailable", "malformed", "stall"] = "normal",
    probe: ProviderProbe | None = None,
) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    state = probe or ProviderProbe()

    @app.post("/v1/chat/completions")
    async def complete(request: Request) -> Response:
        state.calls += 1
        payload = await request.json()
        if payload.get("model") != "fixture-model":
            return JSONResponse({"error": {"message": "unknown fixture model"}}, status_code=404)
        if mode == "unavailable":
            return JSONResponse({"error": {"message": "private provider detail"}}, status_code=503)

        async def body() -> AsyncIterator[bytes]:
            try:
                if mode == "stall":
                    await asyncio.sleep(3600)
                if mode == "malformed":
                    yield b"data: {invalid-json}\n\n"
                    return
                for chunk in chunks:
                    data = {"choices": [{"delta": {"content": chunk}, "finish_reason": None}]}
                    frame = ("data: " + json.dumps(data) + "\n\n").encode()
                    # Deliberately fragment protocol frames independently of TCP boundaries.
                    yield frame[:7]
                    await asyncio.sleep(0)
                    yield frame[7:]
                yield b'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n'
                yield b"data: [DONE]\n\n"
            finally:
                state.closed_streams += 1

        return StreamingResponse(body(), media_type="text/event-stream")

    return app
