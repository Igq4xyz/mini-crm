"""Cuenta local y sesiones."""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE usuarios (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE CHECK (username = 'jefe'),
            password_hash TEXT NOT NULL,
            fecha_actualizacion TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE sesiones (
            token_hash CHAR(64) PRIMARY KEY,
            usuario_id BIGINT NOT NULL REFERENCES usuarios (id) ON DELETE CASCADE,
            creada TIMESTAMPTZ NOT NULL DEFAULT now(),
            ultimo_uso TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )


def downgrade() -> None:
    raise RuntimeError("Migración destructiva: requiere autorización y un backup previo.")
