"""Persistencia de clientes."""

from sqlalchemy import (
    ColumnElement,
    Connection,
    delete,
    exists,
    false,
    func,
    insert,
    or_,
    select,
    update,
)

from app.config import PAGE_SIZE
from app.domain import telefono as tel
from app.repositories.tables import clientes


def _filtro_telefono(conn: Connection, telefono: str) -> ColumnElement[bool]:
    """Si hay coincidencias exactas, solo esas; si no, las que contienen la secuencia."""
    buscado = tel.normalizar(telefono)
    if not buscado:
        return false()
    guardado = func.regexp_replace(
        func.regexp_replace(clientes.c.telefono, tel.SEPARADORES, "", "g"), tel.PREFIJO, ""
    )
    exacto = guardado == buscado
    if conn.scalar(select(exists().select_from(clientes).where(exacto))):
        return exacto
    return guardado.contains(buscado, autoescape=True)


def listar(
    conn: Connection, page: int, nombre: str | None = None, telefono: str | None = None
) -> tuple[list[dict], int]:
    filtros = []
    if nombre:
        # Prefijo de nombre o de apellidos; autoescape trata % y _ como texto literal.
        filtros.append(
            or_(
                clientes.c.nombre.istartswith(nombre, autoescape=True),
                clientes.c.apellidos.istartswith(nombre, autoescape=True),
            )
        )
    if telefono:
        filtros.append(_filtro_telefono(conn, telefono))

    total =conn.scalar(select(func.count()).select_from(clientes).where(*filtros))
    filas = conn.execute(
        select(clientes)
        .where(*filtros)
        .order_by(clientes.c.fecha_creacion.desc(), clientes.c.id.desc())
        .limit(PAGE_SIZE)
        .offset((page - 1) * PAGE_SIZE)
    )
    return [dict(f) for f in filas.mappings()], total


def obtener(conn: Connection, cliente_id: int) -> dict | None:
    fila = conn.execute(select(clientes).where(clientes.c.id == cliente_id)).mappings().first()
    return dict(fila) if fila else None


def crear(conn: Connection, datos: dict) -> dict:
    return dict(conn.execute(insert(clientes).values(**datos).returning(clientes)).mappings().one())


def modificar(conn: Connection, cliente_id: int, datos: dict) -> dict | None:
    fila = (
        conn.execute(
            update(clientes)
            .where(clientes.c.id == cliente_id)
            .values(**datos, fecha_actualizacion=func.now())
            .returning(clientes)
        )
        .mappings()
        .first()
    )
    return dict(fila) if fila else None


def eliminar(conn: Connection, cliente_id: int) -> bool:
    return conn.execute(delete(clientes).where(clientes.c.id == cliente_id)).rowcount == 1
