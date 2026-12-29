"""Rutas de acceso."""

from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response

from app.api.deps import COOKIE, Conn, sesion
from app.api.schemas import Credenciales
from app.security.limiter import limitador
from app.use_cases import acceso

router = APIRouter(prefix="/api/auth")


@router.post("/login", status_code=204)
def login(datos: Credenciales, request: Request, conn: Conn) -> Response:
    origen = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    if not limitador.intentar(origen):
        raise HTTPException(429, "Demasiados intentos. Espera un minuto.")
    token = acceso.entrar(conn, datos.username, datos.password)
    if token is None:
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    limitador.acierto(origen)
    response = Response(status_code=204)
    # Sin Secure: el acceso es por HTTP (riesgo aceptado, ver docs/03-architecture.md).
    response.set_cookie(COOKIE, token, httponly=True, samesite="strict", path="/")
    return response


@router.post("/logout", status_code=204)
def logout(conn: Conn, crm_session: Annotated[str | None, Cookie()] = None) -> Response:
    if crm_session:
        acceso.salir(conn, crm_session)
    response = Response(status_code=204)
    response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict")
    return response


@router.get("/session")
def estado(usuario: Annotated[str, Depends(sesion)]) -> dict[str, str]:
    return {"username": usuario}
