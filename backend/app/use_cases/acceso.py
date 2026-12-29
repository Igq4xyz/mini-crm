"""Inicio, comprobación y cierre de sesión."""

from functools import lru_cache

from sqlalchemy import Connection

from app.config import SESSION_IDLE, SESSION_MAX
from app.repositories import acceso
from app.security import passwords


@lru_cache
def _hash_senuelo() -> str:
    """Iguala el tiempo de respuesta cuando el usuario no existe."""
    return passwords.hash_password(passwords.nuevo_token())


def entrar(conn: Connection, username: str, password: str) -> str | None:
    """Devuelve un token de sesión o None si las credenciales no son válidas."""
    usuario = acceso.usuario(conn, username)
    guardado = usuario["password_hash"] if usuario else _hash_senuelo()
    if not passwords.verificar(password, guardado) or usuario is None:
        return None
    acceso.borrar_caducadas(conn, SESSION_IDLE, SESSION_MAX)
    token = passwords.nuevo_token()
    acceso.crear_sesion(conn, passwords.hash_token(token), usuario["id"])
    return token


def usuario_de_sesion(conn: Connection, token: str) -> str | None:
    return acceso.usar_sesion(conn, passwords.hash_token(token), SESSION_IDLE, SESSION_MAX)


def salir(conn: Connection, token: str) -> None:
    acceso.borrar_sesion(conn, passwords.hash_token(token))
