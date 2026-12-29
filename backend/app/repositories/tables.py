"""Descripción de las tablas. El esquema lo crean las migraciones."""

from sqlalchemy import BigInteger, Column, DateTime, MetaData, Numeric, String, Table, Text

metadata = MetaData()


def _fecha(nombre: str) -> Column:
    return Column(nombre, DateTime(timezone=True))


clientes = Table(
    "clientes",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("nombre", String(100)),
    Column("apellidos", String(150)),
    Column("telefono", String(30)),
    Column("email", String(255)),
    _fecha("fecha_creacion"),
    _fecha("fecha_actualizacion"),
)

compras = Table(
    "compras",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("cliente_id", BigInteger),
    Column("descripcion", String(255)),
    Column("importe", Numeric(10, 2)),
    _fecha("fecha_compra"),
    _fecha("fecha_creacion"),
    _fecha("fecha_actualizacion"),
)

usuarios = Table(
    "usuarios",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("username", String(50)),
    Column("password_hash", Text),
    _fecha("fecha_actualizacion"),
)

sesiones = Table(
    "sesiones",
    metadata,
    Column("token_hash", String(64), primary_key=True),
    Column("usuario_id", BigInteger),
    _fecha("creada"),
    _fecha("ultimo_uso"),
)
