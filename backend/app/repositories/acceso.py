"""Persistencia de la cuenta y las sesiones."""

from datetime import timedelta

from sqlalchemy import Connection, delete, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert

from app.repositories.tables import sesiones, usuarios


def usuario(conn: Connection, username: str) -> dict | None:
    fila = conn.execute(select(usuarios).where(usuarios.c.username == username)).mappings().first()
    return dict(fila) if fila else None


def guardar_usuario(conn: Connection, username: str, password_hash: str) -> None:
    """Crea la cuenta o cambia su contraseña, e invalida las sesiones abiertas."""
    sentencia = insert(usuarios).values(username=username, password_hash=password_hash)
    conn.execute(
        sentencia.on_conflict_do_update(
            index_elements=["username"],
            set_={"password_hash": password_hash, "fecha_actualizacion": func.now()},
        )
    )
    conn.execute(delete(sesiones))


def crear_sesion(conn: Connection, token_hash: str, usuario_id: int) -> None:
    conn.execute(insert(sesiones).values(token_hash=token_hash, usuario_id=usuario_id))


def usar_sesion(conn: Connection, token_hash: str, idle: timedelta, maximo: timedelta) -> str | None:
    """Renueva la sesión si sigue vigente y devuelve el nombre de usuario."""
    return conn.scalar(
        update(sesiones)
        .where(
            sesiones.c.token_hash == token_hash,
            sesiones.c.usuario_id == usuarios.c.id,
            sesiones.c.ultimo_uso > func.now() - idle,
            sesiones.c.creada > func.now() - maximo,
        )
        .values(ultimo_uso=func.now())
        .returning(usuarios.c.username)
    )


def borrar_sesion(conn: Connection, token_hash: str) -> None:
    conn.execute(delete(sesiones).where(sesiones.c.token_hash == token_hash))


def borrar_caducadas(conn: Connection, idle: timedelta, maximo: timedelta) -> None:
    conn.execute(
        delete(sesiones).where(
            or_(sesiones.c.ultimo_uso <= func.now() - idle, sesiones.c.creada <= func.now() - maximo)
        )
    )
