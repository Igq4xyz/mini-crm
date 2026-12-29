"""Validaciones de compra."""

import re
from decimal import Decimal

from app.domain.texto import texto_obligatorio

_IMPORTE = re.compile(r"[0-9]{1,8}(\.[0-9]{1,2})?")


def descripcion(valor: object) -> str:
    return texto_obligatorio(valor, 255)


def importe(valor: object) -> Decimal:
    """Acepta solo texto decimal para no perder precisión ni redondear sin aviso."""
    if not isinstance(valor, str):
        raise ValueError('Debe ser un texto decimal, por ejemplo "12.50"')
    limpio = valor.strip()
    if limpio.startswith("-"):
        raise ValueError("El importe no puede ser negativo")
    if not _IMPORTE.fullmatch(limpio):
        raise ValueError("Importe no válido: máximo 99999999.99 y dos decimales")
    return Decimal(limpio)
