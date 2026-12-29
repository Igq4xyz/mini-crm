"""Dependencias compartidas por las rutas."""

from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Path, Query
from sqlalchemy import Connection

from app.repositories.db import get_conn
from app.use_cases import acceso

COOKIE = "crm_session"

# scope="function" confirma la transacción antes de enviar la respuesta.
Conn = Annotated[Connection, Depends(get_conn, scope="function")]
Id = Annotated[int, Path(ge=1, le=2**63 - 1)]
Page = Annotated[int, Query(ge=1, le=1_000_000)]


def sesion(conn: Conn, crm_session: Annotated[str | None, Cookie()] = None) -> str:
    usuario = acceso.usuario_de_sesion(conn, crm_session) if crm_session else None
    if usuario is None:
        raise HTTPException(401, "Inicia sesión para continuar")
    return usuario
