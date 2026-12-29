"""Limpieza común de campos de texto."""


def texto_opcional(valor: object, maximo: int) -> str | None:
    """Recorta espacios y convierte el texto vacío en None."""
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise ValueError("Debe ser texto")
    limpio = valor.strip()
    if "\x00" in limpio:
        raise ValueError("Contiene caracteres no válidos")
    if len(limpio) > maximo:
        raise ValueError(f"Máximo {maximo} caracteres")
    return limpio or None


def texto_obligatorio(valor: object, maximo: int) -> str:
    limpio = texto_opcional(valor, maximo)
    if limpio is None:
        raise ValueError("Campo obligatorio")
    return limpio
