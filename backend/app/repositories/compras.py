"""Persistencia de compras."""

from sqlalchemy import Connection, delete, func, insert, select, update

from app.config import PAGE_SIZE
from app.repositories.tables import compras


def historial(conn: Connection, cliente_id: int, page: int) -> tuple[list[dict], int]:
    filtro = compras.c.cliente_id == cliente_id
    total = conn.scalar(select(func.count()).select_from(compras).where(filtro))
    filas = conn.execute(
        select(compras)
        .where(filtro)
        .order_by(compras.c.fecha_compra.desc(), compras.c.id.desc())
        .limit(PAGE_SIZE)
        .offset((page - 1) * PAGE_SIZE)
    )
    return [dict(f) for f in filas.mappings()], total


def obtener(conn: Connection, compra_id: int) -> dict | None:
    fila = conn.execute(select(compras).where(compras.c.id == compra_id)).mappings().first()
    return dict(fila) if fila else None


def crear(conn: Connection, cliente_id: int, datos: dict) -> dict:
    sentencia = insert(compras).values(cliente_id=cliente_id, **datos).returning(compras)
    return dict(conn.execute(sentencia).mappings().one())


def modificar(conn: Connection, compra_id: int, datos: dict) -> dict | None:
    fila = (
        conn.execute(
            update(compras)
            .where(compras.c.id == compra_id)
            .values(**datos, fecha_actualizacion=func.now())
            .returning(compras)
        )
        .mappings()
        .first()
    )
    return dict(fila) if fila else None


def eliminar(conn: Connection, compra_id: int) -> bool:
    return conn.execute(delete(compras).where(compras.c.id == compra_id)).rowcount == 1
