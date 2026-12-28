import logging
from typing import cast

from fastapi import Request, Response, status
from fastapi.applications import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.utils import is_body_allowed_for_status_code
from starlette.exceptions import HTTPException
from starlette.types import ExceptionHandler

from app.api.schemas.error import ErrorDetail, ErrorResponse
from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
    TRCException,
)

logger = logging.getLogger(__name__)

# Validation Maps

APPLICATION_EXCEPTION_STATUS_MAP = {
    NotFoundException: status.HTTP_404_NOT_FOUND,
    ConflictException: status.HTTP_409_CONFLICT,
    ForbiddenException: status.HTTP_403_FORBIDDEN,
}

HTTP_ERROR_MAP = {
    status.HTTP_400_BAD_REQUEST: ("BAD_REQUEST", "Bad request"),
    status.HTTP_401_UNAUTHORIZED: ("UNAUTHORIZED", "Authentication required"),
    status.HTTP_403_FORBIDDEN: ("OPERATION_FORBIDDEN", "Operation forbidden"),
    status.HTTP_404_NOT_FOUND: ("RESOURCE_NOT_FOUND", "Resource not found"),
    status.HTTP_405_METHOD_NOT_ALLOWED: ("METHOD_NOT_ALLOWED", "Method not allowed"),
    status.HTTP_409_CONFLICT: ("RESOURCE_CONFLICT", "Resource conflict"),
    status.HTTP_422_UNPROCESSABLE_CONTENT: (
        "VALIDATION_ERROR",
        "Request validation failed",
    ),
    status.HTTP_429_TOO_MANY_REQUESTS: ("TOO_MANY_REQUESTS", "Too many requests"),
    status.HTTP_500_INTERNAL_SERVER_ERROR: (
        "INTERNAL_SERVER_ERROR",
        "An unexpected error occurred",
    ),
    status.HTTP_503_SERVICE_UNAVAILABLE: (
        "SERVICE_UNAVAILABLE",
        "Service temporarily unavailable",
    ),
}

VALIDATION_ERROR_MAP: dict[str | None, str] = {
    "missing": "Field required",
    "int_parsing": "Invalid integer",
    "int_type": "Expected an integer",
    "float_parsing": "Invalid number",
    "float_type": "Expected a number",
    "string_type": "Expected a string",
    "bool_parsing": "Invalid boolean",
    "bool_type": "Expected a boolean",
    "uuid_parsing": "Invalid UUID",
    "uuid_type": "Expected a UUID",
    "list_type": "Expected a list",
    "dict_type": "Expected an object",
    "string_too_short": "String is too short",
    "string_too_long": "String is too long",
    "json_invalid": "Invalid JSON",
}


# Resolvers


def resolve_status_code(exception: TRCException) -> int:
    for exc, code in APPLICATION_EXCEPTION_STATUS_MAP.items():
        if isinstance(exception, exc):
            return code
    return status.HTTP_500_INTERNAL_SERVER_ERROR


def resolve_http_error(status_code: int) -> tuple[str, str]:
    error_tuple = HTTP_ERROR_MAP.get(status_code)
    if error_tuple is not None:
        return error_tuple

    if (status_code >= 500) and (status_code <= 599):
        return ("INTERNAL_SERVER_ERROR", "An unexpected error occurred")

    return ("HTTP_ERROR", "HTTP request failed")


def resolve_validation_field(loc: tuple[str | int, ...] | None) -> str | None:
    if (loc is not None) and loc:
        field = ".".join(map(str, loc))
        return field
    else:
        return None


def resolve_validation_message(error_type: str | None) -> str:
    return VALIDATION_ERROR_MAP.get(error_type, "Invalid value")


# Handlers


async def application_exception_handler(
    request: Request, exception: TRCException
) -> JSONResponse:
    status_code = resolve_status_code(exception)
    if status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        logger.exception(exc_info=exception, msg="Unmapped application exception occurred")
        error_code = "INTERNAL_SERVER_ERROR"
        message = "An unexpected error occurred"
    else:
        error_code = exception.error_code
        message = exception.message

    response = ErrorResponse(error_code=error_code, message=message)
    return JSONResponse(
        status_code=status_code, content=response.model_dump(mode="json")
    )


async def http_exception_handler(
    request: Request, exception: HTTPException
) -> Response:
    status_code = exception.status_code
    headers = exception.headers

    if is_body_allowed_for_status_code(status_code):
        error_tuple = resolve_http_error(status_code)
        response = ErrorResponse(error_code=error_tuple[0], message=error_tuple[1])
        return JSONResponse(
            status_code=status_code,
            headers=headers,
            content=response.model_dump(mode="json"),
        )
    else:
        return Response(
            status_code=status_code,
            headers=headers,
        )


async def request_validation_exception_handler(
    request: Request, exception: RequestValidationError
) -> Response:
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    http_error = resolve_http_error(status_code)
    errors = exception.errors()
    dets: list[ErrorDetail] = []

    for error in errors:
        field = resolve_validation_field(error.get("loc"))
        message = resolve_validation_message(error.get("type"))
        dets.append(ErrorDetail(field=field, message=message))

    response = ErrorResponse(
        error_code=http_error[0], message=http_error[1], details=dets
    )

    return JSONResponse(
        status_code=status_code, content=response.model_dump(mode="json")
    )


async def unexpected_exception_handler(
    request: Request, exception: Exception
) -> Response:
    st_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    # logger.exception(exc_info=exception, msg="An unexpected error occurred")
    error = resolve_http_error(st_code)
    response = ErrorResponse(error_code=error[0], message=error[1])
    return JSONResponse(
        status_code=st_code,
        content=response.model_dump(mode="json"),
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        TRCException, cast(ExceptionHandler, application_exception_handler)
    )
    app.add_exception_handler(
        HTTPException, cast(ExceptionHandler, http_exception_handler)
    )
    app.add_exception_handler(
        RequestValidationError,
        cast(ExceptionHandler, request_validation_exception_handler),
    )
    app.add_exception_handler(Exception, unexpected_exception_handler)
