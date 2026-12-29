"""Límite de intentos de acceso, en memoria del proceso."""

import time
from collections.abc import Callable
from threading import Lock

MAX_FALLOS = 5
BLOQUEO_SEGUNDOS = 60


class Limitador:
    def __init__(self, reloj: Callable[[], float] = time.monotonic) -> None:
        self._reloj = reloj
        self._fallos: dict[str, tuple[int, float]] = {}
        self._lock = Lock()

    def intentar(self, clave: str) -> bool:
        """Reserva un intento. Cuenta como fallo hasta que se llame a acierto()."""
        with self._lock:
            ahora = self._reloj()
            fallos, ultimo = self._fallos.get(clave, (0, ahora))
            if ahora - ultimo >= BLOQUEO_SEGUNDOS:
                fallos = 0
            if fallos >= MAX_FALLOS:
                return False
            self._fallos[clave] = (fallos + 1, ahora)
            return True

    def acierto(self, clave: str) -> None:
        with self._lock:
            self._fallos.pop(clave, None)

    def reiniciar(self) -> None:
        with self._lock:
            self._fallos.clear()


limitador = Limitador()
