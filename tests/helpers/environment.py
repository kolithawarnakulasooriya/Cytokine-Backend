"""Only synthetic test configuration; never load a sibling environment file."""

from datetime import UTC, datetime
from secrets import token_hex
from uuid import uuid4


def unique_name(prefix: str = "cytokine_test") -> str:
    return f"{prefix}_{uuid4().hex}"


def environment(**overrides: str) -> dict[str, str]:
    values = {
        "CYTOKINE_ENV": "test",
        "CYTOKINE_DATABASE_URL": "postgresql+psycopg://test:test@127.0.0.1:1/cytokine_test_unit",
        "CYTOKINE_CSRF_SIGNING_KEY": token_hex(32),
        "CYTOKINE_CURSOR_SIGNING_KEY": token_hex(32),
        "CYTOKINE_ALLOWED_ORIGINS": "http://localhost:5173",
        "CYTOKINE_BIND_HOST": "127.0.0.1",
        "CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE": "true",
    }
    return values | overrides


class Clock:
    def __init__(self, now: datetime | None = None) -> None:
        self.now = now or datetime(2026, 12, 6, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now
