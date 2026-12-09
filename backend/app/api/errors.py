import logging
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


logger = logging.getLogger(__name__)


def error_response(
    status_code: int,
    code: str,
    message: str,
    fields: list[dict[str, str]] | None = None,
) -> JSONResponse:
    detail: dict[str, Any] = {"code": code, "message": message}
    if fields:
        detail["fields"] = fields
    return JSONResponse(
        status_code=status_code,
        content={"error": detail},
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    fields = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
        }
        for error in exc.errors()
    ]
    return error_response(
        422,
        "validation_error",
        "Request validation failed.",
        fields,
    )


async def http_error_handler(request: Request, exc: Exception) -> JSONResponse:
    from fastapi import HTTPException

    if not isinstance(exc, HTTPException):
        raise TypeError("http_error_handler requires an HTTPException")
    if exc.status_code == 404:
        return error_response(404, "not_found", str(exc.detail))
    return error_response(exc.status_code, "request_error", str(exc.detail))


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled API error", exc_info=exc)
    return error_response(
        500,
        "internal_error",
        "An unexpected error occurred.",
    )
