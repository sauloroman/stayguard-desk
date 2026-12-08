"""Centralized HTTP error handlers mirroring BiblioCloud's ErrorHandlerMiddleware."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.domain.errors.domain_errors import DomainError


def register_error_handlers(app: FastAPI) -> None:
    """Register domain, validation, HTTP 404/method, and fallback exception handlers."""

    @app.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = exc.errors()
        first_msg = (
            errors[0].get("msg", "Invalid request payload.")
            if errors
            else "Invalid request payload."
        )
        first_loc = ".".join(str(x) for x in errors[0].get("loc", [])) if errors else ""
        message = f"{first_loc}: {first_msg}" if first_loc else first_msg
        return JSONResponse(
            status_code=400,
            content={"error": message, "details": errors},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        message = "Route not found." if exc.status_code == 404 else str(exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": message},
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(_request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"error": f"Internal server error: {exc}"},
        )
