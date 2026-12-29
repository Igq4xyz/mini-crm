"""Casos de uso de compras e historial."""

from sqlalchemy import Connection
from sqlalchemy.exc import IntegrityError

from app.repositories import compras as repo
from app.use_cases import clientes
from app.use_cases.errores import NoEncontrado


def historial(conn: Connection, cliente_id: int, page: int) -> tuple[list[dict], int]:
    clientes.obtener(conn, cliente_id)
    return repo.historial(conn, cliente_id, page)


def crear(conn: Connection, cliente_id: int, datos: dict) -> dict:
    clientes.obtener(conn, cliente_id)
    try:
        return repo.crear(conn, cliente_id, datos)
    except IntegrityError as error:
        # El cliente se eliminó entre la comprobación y el alta.
        if getattr(error.orig, "sqlstate", None) == "23503":
            raise NoEncontrado("Cliente no encontrado") from error
        raise


def obtener(conn: Connection, compra_id: int) -> dict:
    compra = repo.obtener(conn, compra_id)
    if compra is None:
        raise NoEncontrado("Compra no encontrada")
    return compra


def modificar(conn: Connection, compra_id: int, datos: dict) -> dict:
    compra = repo.modificar(conn, compra_id, datos)
    if compra is None:
        raise NoEncontrado("Compra no encontrada")
    return compra


def eliminar(conn: Connection, compra_id: int) -> None:
    if not repo.eliminar(conn, compra_id):
        raise NoEncontrado("Compra no encontrada")
