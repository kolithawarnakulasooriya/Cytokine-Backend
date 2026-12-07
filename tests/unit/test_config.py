import pytest
from pydantic import ValidationError

from cytokine_backend.config import Settings
from tests.helpers.environment import environment


def settings_from(values: dict[str, str]) -> Settings:
    with pytest.MonkeyPatch.context() as patch:
        import os

        for key in os.environ:
            if key.startswith("CYTOKINE_"):
                patch.delenv(key)
        for key, value in values.items():
            patch.setenv(key, value)
        return Settings(_env_file=None)


def test_missing_configuration_is_rejected_without_input_values() -> None:
    with pytest.raises(ValidationError) as error:
        settings_from({})
    assert "password" not in str(error.value)


@pytest.mark.parametrize(
    "override",
    [
        {"CYTOKINE_ENV": "production"},
        {"CYTOKINE_DATABASE_URL": "sqlite:///private-secret.db"},
        {"CYTOKINE_DATABASE_URL": "postgresql+psycopg://postgres:secret@localhost/cytokine"},
        {"CYTOKINE_ALLOWED_ORIGINS": "*"},
        {"CYTOKINE_ALLOWED_ORIGINS": "http://localhost:5173/path"},
        {"CYTOKINE_ALLOWED_ORIGINS": "https://user:secret@example.org"},
        {"CYTOKINE_BIND_HOST": "0.0.0.0"},
        {"CYTOKINE_CSRF_SIGNING_KEY": "short-secret"},
        {"CYTOKINE_EVENT_HEARTBEAT_SECONDS": "16"},
        {"CYTOKINE_EVENT_RETENTION_SECONDS": "60"},
        {"CYTOKINE_RUN_DEADLINE_SECONDS": "600"},
        {"CYTOKINE_SESSION_IDLE_SECONDS": "9999"},
        {"CYTOKINE_WORKER_RENEW_SECONDS": "31"},
        {"CYTOKINE_STREAM_BATCH_BYTES": "2097152"},
        {"CYTOKINE_STREAM_FRAME_BYTES": "2097152"},
        {"CYTOKINE_INFERENCE_BASE_URL": "http://user:secret@provider/v1?key=secret"},
    ],
)
def test_unsafe_configuration_fails_closed(override: dict[str, str]) -> None:
    with pytest.raises(ValidationError) as error:
        settings_from(environment(**override))
    assert "private-secret" not in str(error.value) and "short-secret" not in str(error.value)


def test_separate_keys_required() -> None:
    values = environment()
    values["CYTOKINE_CURSOR_SIGNING_KEY"] = values["CYTOKINE_CSRF_SIGNING_KEY"]
    with pytest.raises(ValidationError):
        settings_from(values)


def test_foundation_has_no_inference_fallback_and_safe_repr() -> None:
    values = environment()
    settings = settings_from(values)
    assert settings.inference_base_url is None
    assert settings.default_model_id is None
    assert not settings.approved_model_ids
    assert values["CYTOKINE_CSRF_SIGNING_KEY"] not in repr(settings)
    assert settings.cookie_name == "cytokine_session"


def test_production_requires_tls_origins_keys_and_secure_cookie() -> None:
    settings = settings_from(
        environment(
            CYTOKINE_ENV="production",
            CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE="false",
            CYTOKINE_BIND_HOST="0.0.0.0",
            CYTOKINE_ALLOWED_ORIGINS="https://app.example.org",
        )
    )
    assert settings.cookie_name == "__Host-cytokine_session"


def test_production_rejects_test_permission_even_with_secure_hosting() -> None:
    with pytest.raises(ValidationError, match="Disposable test mode"):
        settings_from(
            environment(
                CYTOKINE_ENV="production",
                CYTOKINE_ALLOW_INSECURE_LOCAL_COOKIE="false",
                CYTOKINE_BIND_HOST="0.0.0.0",
                CYTOKINE_ALLOWED_ORIGINS="https://app.example.org",
                CYTOKINE_TEST_ALLOW_DISPOSABLE="yes",
            )
        )


def test_runtime_cannot_select_a_fixture_provider() -> None:
    with pytest.raises(ValidationError):
        settings_from(environment(CYTOKINE_PROVIDER_MODE="fixture"))
