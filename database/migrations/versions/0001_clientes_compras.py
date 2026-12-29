"""Tablas clientes y compras."""

from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE clientes (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL CHECK (btrim(nombre) <> ''),
            apellidos VARCHAR(150) NOT NULL CHECK (btrim(apellidos) <> ''),
            telefono VARCHAR(30),
            email VARCHAR(255),
            fecha_creacion TIMESTAMPTZ NOT NULL DEFAULT now(),
            fecha_actualizacion TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute("CREATE INDEX clientes_recientes_idx ON clientes (fecha_creacion DESC, id DESC)")
    op.execute(
        """
        CREATE TABLE compras (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            cliente_id BIGINT NOT NULL REFERENCES clientes (id) ON DELETE CASCADE,
            descripcion VARCHAR(255) NOT NULL CHECK (btrim(descripcion) <> ''),
            importe NUMERIC(10,2) NOT NULL CHECK (importe >= 0),
            fecha_compra TIMESTAMPTZ NOT NULL DEFAULT now(),
            fecha_creacion TIMESTAMPTZ NOT NULL DEFAULT now(),
            fecha_actualizacion TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        "CREATE INDEX compras_cliente_recientes_idx ON compras (cliente_id, fecha_compra DESC, id DESC)"
    )


def downgrade() -> None:
    raise RuntimeError("Migración destructiva: requiere autorización y un backup previo.")
