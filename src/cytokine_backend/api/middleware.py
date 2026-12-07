import logging
from uuid import uuid4

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)


class PrivateResponseMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = uuid4().hex  # Untrusted incoming IDs never become a log/content channel.
        scope.setdefault("state", {})["request_id"] = request_id

        async def send_private(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Cache-Control"] = "no-store"
                headers["X-Request-ID"] = request_id
                logger.info(
                    "request_finished",
                    extra={
                        "safe_fields": {
                            "request_id": request_id,
                            "status": message["status"],
                        }
                    },
                )
            await send(message)

        await self.app(scope, receive, send_private)
