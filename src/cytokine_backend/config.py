"""Validated server-only settings. Importing this module does not read a DB or .env."""

import ipaddress
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import SplitResult, urlsplit

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from cytokine_backend.persistence.database import database_url

ROOT = Path(__file__).resolve().parents[2]
CSV = Annotated[tuple[str, ...], NoDecode]


def server_url(value: str) -> SplitResult:
    try:
        parsed = urlsplit(value)
        _ = parsed.port
        return parsed
    except ValueError:
        raise ValueError("Invalid server URL") from None


def loopback(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CYTOKINE_",
        extra="ignore",
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        hide_input_in_errors=True,
    )
    env: Literal["development", "test", "production"] = "production"
    bind_host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    database_url: SecretStr = Field(repr=False)
    csrf_signing_key: SecretStr = Field(repr=False)
    cursor_signing_key: SecretStr = Field(repr=False)
    allowed_origins: CSV
    allow_insecure_local_cookie: bool = False
    test_allow_disposable: Literal["yes", "no"] = "no"
    provider_mode: Literal["openai_compatible"] = "openai_compatible"
    session_idle_seconds: Literal[1800] = 1800
    session_absolute_seconds: Literal[28800] = 28800
    anonymous_session_seconds: Literal[600] = 600
    run_deadline_seconds: Literal[120] = 120
    event_heartbeat_seconds: int = Field(default=15, ge=1, le=15)
    event_retention_seconds: int = Field(default=86400, ge=86400)
    idempotency_retention_seconds: int = Field(default=86400, ge=86400)
    database_pool_size: int = Field(default=5, ge=1, le=32)
    database_pool_timeout_seconds: float = Field(default=5, gt=0, le=10)
    database_statement_timeout_ms: int = Field(default=5000, ge=100, le=10000)
    database_lock_timeout_ms: int = Field(default=1000, ge=100, le=5000)
    max_active_runs_per_user: int = Field(default=2, ge=1, le=16)
    worker_slots: int = Field(default=1, ge=1, le=16)
    worker_lease_seconds: int = Field(default=30, ge=10, le=120)
    worker_renew_seconds: int = Field(default=5, ge=1, le=15)
    worker_poll_seconds: float = Field(default=1, gt=0, le=5)
    subscriber_lease_seconds: int = Field(default=30, ge=10, le=120)
    subscriber_renew_seconds: int = Field(default=5, ge=1, le=15)
    stream_send_timeout_seconds: float = Field(default=5, gt=0, le=15)
    stream_access_check_seconds: int = Field(default=15, ge=1, le=15)
    max_streams_per_user: int = Field(default=4, ge=1, le=16)
    max_streams_per_process: int = Field(default=64, ge=1, le=256)
    stream_batch_rows: int = Field(default=100, ge=1, le=100)
    stream_batch_bytes: int = Field(default=1048576, ge=1024, le=1048576)
    stream_frame_bytes: int = Field(default=1048576, ge=1024, le=1048576)
    stream_delta_bytes: int = Field(default=65536, ge=1, le=65536)
    assistant_content_bytes: int = Field(default=131072, ge=1, le=131072)
    http_connect_timeout_seconds: float = Field(default=5, gt=0, le=15)
    http_read_timeout_seconds: float = Field(default=15, gt=0, le=120)
    http_max_connections: int = Field(default=32, ge=1, le=128)
    login_account_failures: int = Field(default=5, ge=1, le=20)
    login_network_failures: int = Field(default=20, ge=1, le=100)
    login_window_seconds: int = Field(default=900, ge=60, le=3600)
    inference_base_url: str | None = Field(default=None, repr=False)
    inference_api_key: SecretStr | None = Field(default=None, repr=False)
    approved_model_ids: CSV = ()
    default_model_id: str | None = None

    @field_validator("allowed_origins", "approved_model_ids", mode="before")
    @classmethod
    def parse_csv(cls, value: object) -> object:
        if isinstance(value, str):
            parts = tuple(part.strip() for part in value.split(",") if part.strip())
            if len(set(parts)) != len(parts):
                raise ValueError("Duplicate configuration entries are not allowed")
            return parts
        return value

    @field_validator("inference_base_url", "inference_api_key", "default_model_id", mode="before")
    @classmethod
    def empty_is_unset(cls, value: object) -> object:
        return None if value == "" else value

    @field_validator("database_url")
    @classmethod
    def postgres_only(cls, value: SecretStr) -> SecretStr:
        database_url(value.get_secret_value())
        return value

    @field_validator("csrf_signing_key", "cursor_signing_key")
    @classmethod
    def strong_key(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().encode()) < 32:
            raise ValueError("A server signing key must contain at least 32 random bytes")
        return value

    @field_validator(
        "session_idle_seconds",
        "session_absolute_seconds",
        "anonymous_session_seconds",
        "run_deadline_seconds",
        mode="before",
    )
    @classmethod
    def fixed_integer_policy(cls, value: object) -> object:
        if isinstance(value, str) and value.isascii() and value.isdigit():
            return int(value)
        return value

    @model_validator(mode="after")
    def safe_policy(self) -> Settings:
        if self.csrf_signing_key == self.cursor_signing_key:
            raise ValueError("Purpose-separated signing keys are required")
        if not self.allowed_origins:
            raise ValueError("At least one exact application origin is required")
        for origin in self.allowed_origins:
            parsed = server_url(origin)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or parsed.path
                or parsed.query
                or parsed.fragment
                or "*" in origin
                or any(char.isspace() for char in origin)
            ):
                raise ValueError("Allowed origins must be exact HTTP(S) origins")
            # Access .port to reject malformed/out-of-range values without echoing input.
            try:
                _ = parsed.port
            except ValueError:
                raise ValueError("Invalid origin port") from None
            if parsed.scheme != "https" and not (
                self.env != "production" and loopback(parsed.hostname)
            ):
                raise ValueError("Non-local application origins require HTTPS")
        if self.allow_insecure_local_cookie and (
            self.env == "production"
            or not loopback(self.bind_host)
            or any(not loopback(urlsplit(origin).hostname or "") for origin in self.allowed_origins)
        ):
            raise ValueError("Insecure cookies require non-production loopback-only hosting")
        if self.env == "production" and self.test_allow_disposable != "no":
            raise ValueError("Disposable test mode cannot enter production")
        if self.worker_renew_seconds * 2 >= self.worker_lease_seconds:
            raise ValueError("Worker renewal must leave at least half a lease for recovery")
        if self.subscriber_renew_seconds * 2 >= self.subscriber_lease_seconds:
            raise ValueError("Subscriber renewal must leave at least half a lease for recovery")
        if self.stream_delta_bytes > self.stream_frame_bytes:
            raise ValueError("Delta size exceeds the encoded frame limit")
        if self.assistant_content_bytes * 6 + 2048 > self.stream_frame_bytes:
            raise ValueError("Assistant content must fit the final encoded frame")
        if self.stream_frame_bytes > self.stream_batch_bytes:
            raise ValueError("A batch must fit at least one maximum frame")
        if self.max_streams_per_user > self.max_streams_per_process:
            raise ValueError("User stream quota cannot exceed the process quota")
        if self.inference_base_url is not None:
            parsed = server_url(self.inference_base_url)
            if (
                parsed.scheme not in {"http", "https"}
                or not parsed.hostname
                or parsed.username is not None
                or parsed.password is not None
                or parsed.query
                or parsed.fragment
            ):
                raise ValueError("Inference route must be an explicit server HTTP(S) URL")
            if parsed.scheme != "https" and not (
                self.env != "production" and loopback(parsed.hostname)
            ):
                raise ValueError("Non-local inference transport requires HTTPS")
        if (
            self.default_model_id is not None
            and self.default_model_id not in self.approved_model_ids
        ):
            raise ValueError("Default model must belong to the explicit approved list")
        # Empty provider/catalog configuration is permitted for foundation readiness only.
        # Generation tasks must additionally require verified per-model budgets/configuration.
        return self

    @property
    def cookie_name(self) -> str:
        return "cytokine_session" if self.allow_insecure_local_cookie else "__Host-cytokine_session"
