"""Formato común de errores."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.domain.importacion import ErrorArchivo
from app.use_cases.errores import NoEncontrado

log = logging.getLogger("minicrm")

_CODIGOS = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    422: "validation_error",
    429: "too_many_requests",
    500: "internal_error",
}


def respuesta(
    status: int, mensaje: str, campos: dict[str, str] | None = None, codigo: str | None = None
) -> JSONResponse:
    error: dict = {"code": codigo or _CODIGOS.get(status, "error"), "message": mensaje}
    if campos:
        error["fields"] = campos
    return JSONResponse({"error": error}, status_code=status)


def registrar(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        if any(e["type"] == "json_invalid" for e in exc.errors()):
            return respuesta(400, "El cuerpo no es JSON válido")
        campos = {}
        for error in exc.errors():
            campo = str(error["loc"][-1])
            if error["type"] == "missing":
                campos[campo] = "Campo obligatorio"
            elif error["type"] == "extra_forbidden":
                campos[campo] = "Campo no permitido"
            elif error["type"] == "value_error":
                campos[campo] = error["msg"].removeprefix("Value error, ")
            else:
                campos[campo] = "Valor no válido"
        return respuesta(422, "Revisa los datos", campos)

    @app.exception_handler(NoEncontrado)
    async def no_encontrado(_: Request, exc: NoEncontrado) -> JSONResponse:
        return respuesta(404, str(exc))

    @app.exception_handler(ErrorArchivo)
    async def archivo(_: Request, exc: ErrorArchivo) -> JSONResponse:
        return respuesta(exc.estado, str(exc), exc.campos, exc.codigo)

    @app.exception_handler(HTTPException)
    async def http(_: Request, exc: HTTPException) -> JSONResponse:
        mensajes = {404: "Recurso no encontrado", 405: "Método no permitido", 400: "Petición no válida"}
        return respuesta(exc.status_code, mensajes.get(exc.status_code, str(exc.detail)))

    @app.exception_handler(Exception)
    async def interno(_: Request, exc: Exception) -> JSONResponse:
        log.error("Error no controlado: %s", type(exc).__name__)
        return respuesta(500, "Error interno. Inténtalo de nuevo.")
