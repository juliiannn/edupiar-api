from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.exception.api_error import build_error_body
from app.exception.api_exception import ApiException, PasswordChangeRequiredException, TooManyRequestsException

_HTTP_ERRORS = {401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 405: "Method Not Allowed"}


def register_exception_handlers(app: FastAPI) -> None:
    """Registra los manejadores globales de errores. Todas las respuestas de error tienen el mismo formato:
    timestamp, status, error, message y path (la app muestra 'message')."""

    @app.exception_handler(ApiException)
    async def api_exception_handler(request: Request, exc: ApiException):
        # "error" permite a la app reconocer casos especiales sin leer el mensaje
        error = {PasswordChangeRequiredException: "Password Change Required",
                 TooManyRequestsException: "Too Many Requests"}.get(type(exc), "Business Error")
        return JSONResponse(
            status_code=exc.status_code,
            content=build_error_body(exc.status_code, error, exc.message, request.url.path),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        message = exc.detail if isinstance(exc.detail, str) else "Error en la petición"
        status_code = exc.status_code
        if message == "Not authenticated":   # falta el encabezado Authorization: Bearer <token>
            status_code, message = 401, "Debe iniciar sesión"
        return JSONResponse(
            status_code=status_code,
            content=build_error_body(status_code, _HTTP_ERRORS.get(status_code, "Error"), message, request.url.path),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        def field(e):
            return ".".join(str(p) for p in e["loc"] if p not in ("body", "query", "path"))

        messages = "; ".join(f"{field(e)}: {e['msg'].removeprefix('Value error, ')}" for e in exc.errors())
        return JSONResponse(status_code=400, content=build_error_body(400, "Bad Request", messages, request.url.path))

    @app.exception_handler(IntegrityError)
    async def integrity_exception_handler(request: Request, exc: IntegrityError):
        return JSONResponse(
            status_code=409,
            content=build_error_body(409, "Conflict", "Ya existe un registro con esos datos", request.url.path),
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content=build_error_body(500, "Internal Server Error", "Error interno del servidor", request.url.path),
        )
