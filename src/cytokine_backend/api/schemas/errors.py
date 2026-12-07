from pydantic import Field

from cytokine_backend.api.schemas.base import PublicModel
from cytokine_backend.domain.errors import ErrorCode


class RunError(PublicModel):
    code: ErrorCode
    message: str


class ErrorBody(RunError):
    request_id: str = Field(min_length=1)
    retryable: bool


class ApiError(PublicModel):
    error: ErrorBody
