from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from cytokine_backend.api.schemas.errors import ApiError, ErrorBody
from cytokine_backend.domain.errors import ERROR_POLICY, DomainError, ErrorCode


def error_response(request: Request, code: ErrorCode, status: int | None = None) -> JSONResponse:
    default_status, message, retryable = ERROR_POLICY[code]
    request_id = getattr(request.state, "request_id", None) or uuid4().hex
    payload = ApiError(
        error=ErrorBody(
            code=code,
            message=message,
            request_id=request_id,
            retryable=retryable,
        )
    )
    return JSONResponse(
        status_code=status or default_status,
        content=payload.model_dump(mode="json"),
        headers={"Cache-Control": "no-store", "X-Request-ID": request_id},
    )


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_failure(request: Request, exc: DomainError) -> JSONResponse:
        return error_response(request, exc.code)

    @app.exception_handler(RequestValidationError)
    async def validation_failure(request: Request, exc: RequestValidationError) -> JSONResponse:
        return error_response(request, ErrorCode.VALIDATION_ERROR)

    @app.exception_handler(HTTPException)
    async def http_failure(request: Request, exc: HTTPException) -> JSONResponse:
        code = ErrorCode.RESOURCE_NOT_FOUND if exc.status_code == 404 else ErrorCode.INVALID_REQUEST
        if exc.status_code >= 500:
            code = ErrorCode.SERVICE_UNAVAILABLE
        return error_response(request, code, exc.status_code)

    @app.exception_handler(Exception)
    async def unexpected_failure(request: Request, exc: Exception) -> JSONResponse:
        return error_response(request, ErrorCode.SERVICE_UNAVAILABLE)
