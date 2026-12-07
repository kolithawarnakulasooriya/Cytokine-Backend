import json
import logging
import logging.config
import re
from collections.abc import Mapping

_ID = re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
_EVENTS = {"request_finished", "startup_ready", "startup_rejected", "application_event"}


def safe_fields(fields: Mapping[str, object]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key in ("request_id", "run_id", "chat_id"):
        value = fields.get(key)
        if isinstance(value, str) and _ID.fullmatch(value):
            result[key] = value
    status = fields.get("status")
    if type(status) is int and 100 <= status <= 599:
        result["status"] = status
    return result


class SafeFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        fields = getattr(record, "safe_fields", {})
        payload: dict[str, object] = {
            "event": record.msg
            if isinstance(record.msg, str) and record.msg in _EVENTS
            else "application_event",
            "level": record.levelname,
        }
        if isinstance(fields, Mapping):
            payload.update(safe_fields(fields))
        # Never format record.args, exc_info, stack_info or arbitrary messages.
        return json.dumps(payload, separators=(",", ":"))


def configure_logging() -> None:
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {"safe": {"()": SafeFormatter}},
            "handlers": {"safe": {"class": "logging.StreamHandler", "formatter": "safe"}},
            "root": {"handlers": ["safe"], "level": "INFO"},
            "loggers": {
                name: {"handlers": ["safe"], "level": "INFO", "propagate": False}
                for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "httpx", "httpcore")
            },
        }
    )
