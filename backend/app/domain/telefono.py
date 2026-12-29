"""Formato y normalización del teléfono.

La normalización solo se usa para comparar; el teléfono se guarda como se escribe.
El repositorio aplica las mismas reglas en SQL.
"""

import re

SEPARADORES = r"[ .()-]"
PREFIJO = r"^\+34"

_PERMITIDO = re.compile(r"[0-9 +.()-]+")


def validar(telefono: str | None) -> str | None:
    if telefono is None:
        return None
    if not _PERMITIDO.fullmatch(telefono) or not re.search(r"[0-9]", telefono):
        raise ValueError("Solo se admiten números, espacios y los signos + - . ( )")
    return telefono


def normalizar(telefono: str) -> str:
    return re.sub(PREFIJO, "", re.sub(SEPARADORES, "", telefono))
