"""Hash de contraseñas con scrypt y de tokens de sesión con SHA-256."""

import hashlib
import hmac
import secrets

_N, _R, _P = 2**15, 8, 1
_MAXMEM = 64 * 1024 * 1024


def _derivar(password: str, sal: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(password.encode(), salt=sal, n=n, r=r, p=p, maxmem=_MAXMEM, dklen=32)


def hash_password(password: str) -> str:
    sal = secrets.token_bytes(16)
    derivada = _derivar(password, sal, _N, _R, _P)
    return f"scrypt${_N}${_R}${_P}${sal.hex()}${derivada.hex()}"


def verificar(password: str, guardado: str) -> bool:
    _, n, r, p, sal, esperado = guardado.split("$")
    derivada = _derivar(password, bytes.fromhex(sal), int(n), int(r), int(p))
    return hmac.compare_digest(derivada, bytes.fromhex(esperado))


def nuevo_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
