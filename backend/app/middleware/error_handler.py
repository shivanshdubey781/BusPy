import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_api_request(request: Request, call_next):
        logger.info("API Request: %s %s", request.method, request.url.path)
        return await call_next(request)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        if exc.status_code == 404:
            logger.error("Missing JSON or route not found: %s", exc.detail)
        elif exc.status_code == 400:
            logger.warning("Validation Failure: %s", exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "path": str(request.url.path)})

    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        logger.warning("Validation Failure: %s", exc.errors())
        return JSONResponse(status_code=400, content={"detail": exc.errors(), "path": str(request.url.path)})

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled Exception: %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_server_error",
                "message": "An unexpected portal error occurred.",
                "path": str(request.url.path),
            },
        )
