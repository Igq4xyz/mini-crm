"""Conexión: una transacción por petición."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Connection, Engine, create_engine

from app.config import database_url


@lru_cache
def engine() -> Engine:
    # hide_parameters evita que datos personales acaben en los registros de error.
    return create_engine(database_url(), pool_pre_ping=True, hide_parameters=True)


def get_conn() -> Iterator[Connection]:
    with engine().begin() as connection:
        yield connection
