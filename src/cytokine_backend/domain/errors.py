from enum import StrEnum


class ErrorCode(StrEnum):
    INVALID_REQUEST = "INVALID_REQUEST"
    INVALID_EVENT_CURSOR = "INVALID_EVENT_CURSOR"
    AUTH_REQUIRED = "AUTH_REQUIRED"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    SESSION_EXPIRED = "SESSION_EXPIRED"
    CSRF_INVALID = "CSRF_INVALID"
    MODEL_FORBIDDEN = "MODEL_FORBIDDEN"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    RUN_ACTIVE = "RUN_ACTIVE"
    CHAT_VERSION_CONFLICT = "CHAT_VERSION_CONFLICT"
    IDEMPOTENCY_CONFLICT = "IDEMPOTENCY_CONFLICT"
    EVENTS_EXPIRED = "EVENTS_EXPIRED"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    CONTEXT_LIMIT = "CONTEXT_LIMIT"
    RATE_LIMITED = "RATE_LIMITED"
    INFERENCE_UNAVAILABLE = "INFERENCE_UNAVAILABLE"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    RUN_TIMEOUT = "RUN_TIMEOUT"


ERROR_POLICY: dict[ErrorCode, tuple[int, str, bool]] = {
    ErrorCode.INVALID_REQUEST: (400, "Invalid request.", False),
    ErrorCode.INVALID_EVENT_CURSOR: (400, "Invalid event cursor.", False),
    ErrorCode.AUTH_REQUIRED: (401, "Authentication required.", False),
    ErrorCode.INVALID_CREDENTIALS: (401, "Invalid credentials.", False),
    ErrorCode.SESSION_EXPIRED: (401, "Session expired.", False),
    ErrorCode.CSRF_INVALID: (403, "Request verification failed.", False),
    ErrorCode.MODEL_FORBIDDEN: (403, "Model is not permitted.", False),
    ErrorCode.RESOURCE_NOT_FOUND: (404, "Resource not found.", False),
    ErrorCode.RUN_ACTIVE: (409, "A run is already active.", False),
    ErrorCode.CHAT_VERSION_CONFLICT: (409, "Chat version changed.", False),
    ErrorCode.IDEMPOTENCY_CONFLICT: (
        409,
        "Idempotency key conflicts with an earlier action.",
        False,
    ),
    ErrorCode.EVENTS_EXPIRED: (410, "Requested events have expired.", False),
    ErrorCode.VALIDATION_ERROR: (422, "Request validation failed.", False),
    ErrorCode.CONTEXT_LIMIT: (422, "Model context limit exceeded.", False),
    ErrorCode.RATE_LIMITED: (429, "Too many requests.", True),
    ErrorCode.INFERENCE_UNAVAILABLE: (503, "Inference service unavailable.", True),
    ErrorCode.MODEL_UNAVAILABLE: (503, "Model unavailable.", True),
    ErrorCode.SERVICE_UNAVAILABLE: (503, "Service unavailable.", True),
    ErrorCode.RUN_TIMEOUT: (504, "Run deadline exceeded.", False),
}


class DomainError(Exception):
    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        super().__init__(code.value)  # Never accept raw provider/input text as a public message.
