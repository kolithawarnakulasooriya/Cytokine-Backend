import json

from cytokine_backend.logging import safe_fields


def test_only_approved_content_free_fields_survive() -> None:
    data: dict[str, object] = {
        "request_id": "req-123",
        "run_id": "run-123",
        "status": 503,
        "password": "secret-password",
        "cookie": "secret-cookie",
        "csrf_token": "secret-csrf",
        "api_key": "secret-key",
        "prompt": "secret-prompt",
        "transcript": "secret-transcript",
        "headers": {"Authorization": "secret-auth"},
        "exception": RuntimeError("secret-exception"),
        "settings": {"database_url": "secret-db"},
        "body": "secret-input",
    }
    result = safe_fields(data)
    assert result == {"request_id": "req-123", "run_id": "run-123", "status": 503}
    assert "secret-" not in json.dumps(result)


def test_untrusted_correlation_ids_are_not_log_content_channels() -> None:
    assert safe_fields({"request_id": "prompt\ncontent", "run_id": {"secret": "input"}}) == {}
