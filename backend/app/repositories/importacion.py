"""Consultas propias de la importación."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Connection, select, text

from app.repositories.tables import clientes, compras


def bloquear(conn: Connection) -> None:
    """Dos importaciones a la vez no deben crear los mismos registros."""
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtext('minicrm.importacion'))"))


def clientes_existentes(conn: Connection) -> list[dict]:
    columnas = (clientes.c.id, clientes.c.nombre, clientes.c.apellidos, clientes.c.telefono, clientes.c.email)
    return [dict(f) for f in conn.execute(select(*columnas)).mappings()]


def compras_de(conn: Connection, cliente_id: int) -> list[tuple[str, Decimal, datetime]]:
    consulta = select(compras.c.descripcion, compras.c.importe, compras.c.fecha_compra).where(
        compras.c.cliente_id == cliente_id
    )
    return [tuple(f) for f in conn.execute(consulta)]
