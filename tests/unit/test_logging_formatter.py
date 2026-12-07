import json
import logging

from cytokine_backend.logging import SafeFormatter


def test_formatter_ignores_arguments_exception_and_stack_context() -> None:
    record = logging.LogRecord(
        "cytokine",
        logging.ERROR,
        "private-path",
        1,
        "secret-message %s",
        ("secret-arg",),
        (RuntimeError, RuntimeError("secret-exception"), None),
        sinfo="secret-stack",
    )
    record.safe_fields = {"request_id": "req-123", "password": "secret-password"}
    value = SafeFormatter().format(record)
    assert "secret" not in value
    assert json.loads(value) == {
        "event": "application_event",
        "level": "ERROR",
        "request_id": "req-123",
    }
