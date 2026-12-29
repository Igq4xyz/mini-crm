"""Fija o cambia la contraseña de la cuenta local.

Uso: docker compose exec backend python -m app.security.admin
"""

import getpass
import sys

from app.config import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH, USERNAME
from app.repositories import acceso
from app.repositories.db import engine
from app.security.passwords import hash_password


def main() -> int:
    print(f"Contraseña para la cuenta '{USERNAME}' (de {PASSWORD_MIN_LENGTH} a {PASSWORD_MAX_LENGTH} caracteres).")
    password = getpass.getpass("Nueva contraseña: ")
    if len(password) < PASSWORD_MIN_LENGTH:
        print("Demasiado corta. No se ha cambiado nada.", file=sys.stderr)
        return 1
    if len(password) > PASSWORD_MAX_LENGTH:
        print("Demasiado larga. No se ha cambiado nada.", file=sys.stderr)
        return 1
    if getpass.getpass("Repítela: ") != password:
        print("No coinciden. No se ha cambiado nada.", file=sys.stderr)
        return 1
    with engine().begin() as conn:
        acceso.guardar_usuario(conn, USERNAME, hash_password(password))
    print("Contraseña guardada. Las sesiones abiertas se han cerrado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
