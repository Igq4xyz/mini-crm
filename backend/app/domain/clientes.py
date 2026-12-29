"""Validaciones de cliente."""

import re

from app.domain import telefono
from app.domain.texto import texto_obligatorio, texto_opcional

_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def nombre(valor: object) -> str:
    return texto_obligatorio(valor, 100)


def apellidos(valor: object) -> str:
    return texto_obligatorio(valor, 150)


def telefono_opcional(valor: object) -> str | None:
    return telefono.validar(texto_opcional(valor, 30))


def email(valor: object) -> str | None:
    limpio = texto_opcional(valor, 255)
    if limpio is not None and not _EMAIL.fullmatch(limpio):
        raise ValueError("Email no válido")
    return limpio
