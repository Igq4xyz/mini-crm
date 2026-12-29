"""Casos de uso de clientes."""

from sqlalchemy import Connection

from app.repositories import clientes as repo
from app.use_cases.errores import NoEncontrado

listar = repo.listar
crear = repo.crear


def obtener(conn: Connection, cliente_id: int) -> dict:
    cliente = repo.obtener(conn, cliente_id)
    if cliente is None:
        raise NoEncontrado("Cliente no encontrado")
    return cliente


def modificar(conn: Connection, cliente_id: int, datos: dict) -> dict:
    cliente = repo.modificar(conn, cliente_id, datos)
    if cliente is None:
        raise NoEncontrado("Cliente no encontrado")
    return cliente


def eliminar(conn: Connection, cliente_id: int) -> None:
    if not repo.eliminar(conn, cliente_id):
        raise NoEncontrado("Cliente no encontrado")
