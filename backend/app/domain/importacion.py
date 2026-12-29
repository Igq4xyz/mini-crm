"""Reglas de importación: encabezados reconocidos y conversión de celdas."""

import re
import unicodedata
from datetime import date, datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo

from app.domain import clientes, compras

ZONA = ZoneInfo("Europe/Madrid")

# Marcas que el lector pone en lugar de una celda que no se puede usar.
FORMULA = object()
VALOR_ERRONEO = object()

# Encabezados admitidos, ya normalizados (ver normalizar_encabezado).
ALIAS = {
    "clientes": {
        "nombre": ("nombre", "name"),
        "apellidos": ("apellidos", "apellido"),
        "telefono": ("telefono", "tel", "telf", "tlf", "tfno", "movil"),
        "email": ("email", "e mail", "mail", "correo", "correo electronico"),
    },
    "compras": {
        "email": ("email", "e mail", "mail", "correo", "correo electronico"),
        "telefono": ("telefono", "tel", "telf", "tlf", "tfno", "movil"),
        "descripcion": ("descripcion", "concepto", "producto"),
        "importe": ("importe", "precio", "total"),
        "fecha": ("fecha", "fecha compra", "fecha de compra"),
    },
}
OBLIGATORIOS = {"clientes": ("nombre", "apellidos"), "compras": ("descripcion", "importe")}

_IMPORTE_ES = re.compile(r"([0-9]{1,3}(\.[0-9]{3})+|[0-9]+),[0-9]{1,2}")
_FORMATOS_FECHA = tuple(
    base + hora for base in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d") for hora in ("", " %H:%M", " %H:%M:%S")
)


class ErrorArchivo(Exception):
    """El archivo entero se rechaza; no se guarda ninguna fila."""

    def __init__(self, codigo: str, mensaje: str, estado: int = 422, campos: dict[str, str] | None = None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.estado = estado
        self.campos = campos


class ErrorFila(Exception):
    """Solo falla una fila. El mensaje nunca incluye el valor de la celda."""

    def __init__(self, codigo: str, mensaje: str, campo: str | None = None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.campo = campo
        self.mensaje = mensaje


def normalizar_encabezado(valor: object) -> str:
    """Ignora mayúsculas, tildes, espacios repetidos y los signos _ - . : y (€)."""
    if not isinstance(valor, str):
        return ""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", valor.casefold()) if not unicodedata.combining(c))
    return " ".join(re.sub(r"\(\s*(€|eur)\s*\)|[_\-.:€*]", " ", sin_tildes).split())


def letra_columna(indice: int) -> str:
    letras = ""
    indice += 1
    while indice:
        indice, resto = divmod(indice - 1, 26)
        letras = chr(65 + resto) + letras
    return letras


def mapear_encabezados(tipo: str, cabecera: list[object]) -> tuple[dict[str, int], list[str]]:
    """Devuelve {campo: columna} y las letras de las columnas que se ignoran."""
    campo_de = {alias: campo for campo, nombres in ALIAS[tipo].items() for alias in nombres}
    columnas: dict[str, int] = {}
    ignoradas = []
    for indice, titulo in enumerate(cabecera):
        campo = campo_de.get(normalizar_encabezado(titulo))
        if campo is None:
            if titulo is not None and str(titulo).strip():
                ignoradas.append(letra_columna(indice))
            continue
        if campo in columnas:
            raise ErrorArchivo(
                "IMP-E-COLUMNA-DUPLICADA",
                f"Las columnas {letra_columna(columnas[campo])} y {letra_columna(indice)} "
                f"corresponden al mismo campo: {campo}.",
                campos={campo: "Columna repetida"},
            )
        columnas[campo] = indice

    faltan = {c: "Columna obligatoria" for c in OBLIGATORIOS[tipo] if c not in columnas}
    if tipo == "compras" and not {"email", "telefono"} & columnas.keys():
        faltan["email"] = faltan["telefono"] = "Se necesita al menos una de las dos columnas"
    if faltan:
        raise ErrorArchivo(
            "IMP-E-CAMPOS",
            f"No se encuentran columnas obligatorias: {', '.join(faltan)}.",
            campos=faltan,
        )
    return columnas, ignoradas


def _como_texto(valor: object) -> object:
    """Las hojas guardan como número teléfonos o descripciones numéricas."""
    if isinstance(valor, bool):
        raise ValueError("Valor no válido")
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    if isinstance(valor, (int, float)):
        return str(valor)
    if isinstance(valor, (date, time)):
        raise ValueError("No puede ser una fecha")
    return valor


def _importe(valor: object) -> Decimal:
    if isinstance(valor, bool):
        raise ValueError("Importe no válido")
    if isinstance(valor, (int, float)):
        if abs(round(valor, 2) - valor) > 1e-9:
            raise ValueError("El importe admite como máximo dos decimales")
        return compras.importe(f"{valor:.2f}")
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("Campo obligatorio")
    limpio = valor.replace("€", "").replace("\xa0", "").strip()
    if "," in limpio:
        if not _IMPORTE_ES.fullmatch(limpio) and not limpio.startswith("-"):
            raise ValueError("Importe no válido: usa el formato 1234,56")
        limpio = limpio.replace(".", "").replace(",", ".")
    return compras.importe(limpio)


def fecha_compra(valor: object, ahora: datetime) -> datetime | None:
    """None si la celda está vacía. Sin hora se usa el mediodía de Madrid."""
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    momento = None
    if isinstance(valor, datetime):
        momento = valor
    elif isinstance(valor, date):
        momento = datetime.combine(valor, time())
    elif isinstance(valor, str):
        for formato in _FORMATOS_FECHA:
            try:
                momento = datetime.strptime(valor.strip(), formato)
                break
            except ValueError:
                continue
    if momento is None or momento.year < 1900:
        raise ValueError("Fecha no válida: usa dd/mm/aaaa")
    if momento.time() == time():
        momento = momento.replace(hour=12)
    momento = momento.replace(tzinfo=ZONA)
    if momento.date() > ahora.astimezone(ZONA).date():
        raise ErrorFila("FILA-E-FECHA-FUTURA", "La fecha no puede ser futura", "fecha")
    return momento


_CONVERSORES = {
    "nombre": lambda v: clientes.nombre(_como_texto(v)),
    "apellidos": lambda v: clientes.apellidos(_como_texto(v)),
    "telefono": lambda v: clientes.telefono_opcional(_como_texto(v)),
    "email": lambda v: clientes.email(_como_texto(v)),
    "descripcion": lambda v: compras.descripcion(_como_texto(v)),
    "importe": _importe,
}


def convertir_fila(tipo: str, columnas: dict[str, int], valores: list[object], ahora: datetime) -> dict:
    """Valida las celdas reconocidas con las mismas reglas que el alta manual."""
    datos: dict = {}
    for campo in ALIAS[tipo]:
        indice = columnas.get(campo)
        valor = valores[indice] if indice is not None and indice < len(valores) else None
        if valor is FORMULA:
            raise ErrorFila("FILA-E-FORMULA", "No se admiten fórmulas: copia el valor", campo)
        if valor is VALOR_ERRONEO:
            raise ErrorFila("FILA-E-VALOR", "La celda contiene un error", campo)
        try:
            datos[campo] = fecha_compra(valor, ahora) if campo == "fecha" else _CONVERSORES[campo](valor)
        except ValueError as error:
            codigo = "FILA-E-OBLIGATORIO" if str(error) == "Campo obligatorio" else "FILA-E-VALOR"
            raise ErrorFila(codigo, str(error), campo) from error
    return datos
