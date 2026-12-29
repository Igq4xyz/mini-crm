"""Convierte .xlsx, .xls y .csv en filas de valores.

Los archivos se tratan como datos: no se ejecutan macros, fórmulas ni enlaces.
"""

import csv
import io
import zipfile
from collections.abc import Iterable

import openpyxl
import xlrd

from app.domain.importacion import FORMULA, VALOR_ERRONEO, ErrorArchivo

EXTENSIONES = (".xlsx", ".xls", ".csv")
MAX_BYTES = 2 * 1024 * 1024
MAX_FILAS = 2000
MAX_COLUMNAS = 50

# Filas físicas revisadas, contando las vacías intermedias.
_MAX_FILAS_FISICAS = 10 * MAX_FILAS
_MAX_DESCOMPRIMIDO = 30 * 1024 * 1024
_MAX_ENTRADAS = 1000
_ZIP = b"PK\x03\x04"
_OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

Fila = tuple[int, list[object]]


def _ilegible() -> ErrorArchivo:
    return ErrorArchivo("IMP-E-ILEGIBLE", "No se puede leer el archivo. Comprueba que no esté dañado o protegido.")


def _demasiadas() -> ErrorArchivo:
    return ErrorArchivo("IMP-E-FILAS", f"El archivo supera el máximo de {MAX_FILAS} filas.")


def leer(nombre: str, contenido: bytes) -> list[Fila]:
    """Devuelve las filas no vacías como (número de fila en la hoja, valores)."""
    extension = next((e for e in EXTENSIONES if nombre.lower().endswith(e)), None)
    if extension is None:
        raise ErrorArchivo("IMP-E-EXTENSION", "Extensión no admitida. Usa .xlsx, .xls o .csv.", 415)
    if len(contenido) > MAX_BYTES:
        raise ErrorArchivo("IMP-E-TAMANO", "El archivo supera el máximo de 2 MB.", 413)
    if not contenido:
        raise ErrorArchivo("IMP-E-VACIO", "El archivo está vacío.")
    lectores = {".xlsx": _xlsx, ".xls": _xls, ".csv": _csv}
    try:
        return _filtrar(lectores[extension](contenido))
    except ErrorArchivo:
        raise
    except Exception as error:  # Los lectores lanzan errores muy variados ante archivos dañados.
        raise _ilegible() from error


def _vacia(valor: object) -> bool:
    return valor is None or (isinstance(valor, str) and not valor.strip())


def _filtrar(filas: Iterable[list[object]]) -> list[Fila]:
    resultado: list[Fila] = []
    for numero, valores in enumerate(filas, start=1):
        if numero > _MAX_FILAS_FISICAS:
            raise _demasiadas()
        if all(_vacia(v) for v in valores):
            continue
        if len(resultado) > MAX_FILAS:  # la primera es la cabecera
            raise _demasiadas()
        resultado.append((numero, valores))
    return resultado


def _comprobar_zip(contenido: bytes) -> None:
    with zipfile.ZipFile(io.BytesIO(contenido)) as paquete:
        entradas = paquete.infolist()
        if len(entradas) > _MAX_ENTRADAS or sum(e.file_size for e in entradas) > _MAX_DESCOMPRIMIDO:
            raise _ilegible()
        if "xl/workbook.xml" not in paquete.namelist():
            raise _ilegible()
        for entrada in entradas:
            if entrada.filename.lower().endswith((".xml", ".rels", ".vml")):
                # Sin DTD no hay expansión de entidades. Se quitan nulos por si es UTF-16.
                datos = paquete.read(entrada).replace(b"\x00", b"").upper()
                if b"<!DOCTYPE" in datos or b"<!ENTITY" in datos:
                    raise _ilegible()


def _xlsx(contenido: bytes) -> Iterable[list[object]]:
    if not contenido.startswith(_ZIP):
        raise _ilegible()
    _comprobar_zip(contenido)
    # data_only=False para detectar las fórmulas en lugar de usar su último resultado.
    libro = openpyxl.load_workbook(io.BytesIO(contenido), read_only=True, data_only=False, keep_links=False)
    try:
        hoja = libro.worksheets[0]
        hoja.reset_dimensions()  # no fiarse de las dimensiones declaradas
        for celdas in hoja.iter_rows(max_col=MAX_COLUMNAS):
            yield [_celda_xlsx(c) for c in celdas]
    finally:
        libro.close()


def _celda_xlsx(celda) -> object:
    if celda.data_type == "f":
        return FORMULA
    if celda.data_type == "e":
        return VALOR_ERRONEO
    return celda.value


def _xls(contenido: bytes) -> Iterable[list[object]]:
    if not contenido.startswith(_OLE):
        raise _ilegible()
    # El formato .xls solo entrega el resultado guardado de las fórmulas; nada se ejecuta.
    libro = xlrd.open_workbook(file_contents=contenido, logfile=io.StringIO(), on_demand=True)
    hoja = libro.sheet_by_index(0)
    for numero in range(hoja.nrows):
        yield [_celda_xls(c, libro.datemode) for c in hoja.row(numero)[:MAX_COLUMNAS]]


def _celda_xls(celda, modo_fecha: int) -> object:
    if celda.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
        return None
    if celda.ctype == xlrd.XL_CELL_DATE:
        return xlrd.xldate_as_datetime(celda.value, modo_fecha)
    if celda.ctype == xlrd.XL_CELL_BOOLEAN:
        return bool(celda.value)
    if celda.ctype == xlrd.XL_CELL_ERROR:
        return VALOR_ERRONEO
    return celda.value


def _decodificar(contenido: bytes) -> str:
    if contenido.startswith((b"\xff\xfe", b"\xfe\xff")):
        return contenido.decode("utf-16")
    if b"\x00" in contenido:
        raise _ilegible()
    try:
        return contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenido.decode("cp1252")  # CSV guardado por Excel en Windows


def _csv(contenido: bytes) -> Iterable[list[object]]:
    if contenido.startswith((_ZIP, _OLE)):
        raise _ilegible()
    texto = _decodificar(contenido)
    cabecera = next((linea for linea in texto.splitlines() if linea.strip()), "")
    separador = max((";", ",", "\t"), key=cabecera.count)
    for fila in csv.reader(io.StringIO(texto, newline=""), delimiter=separador, strict=True):
        yield [FORMULA if v.lstrip().startswith("=") else v for v in fila[:MAX_COLUMNAS]]
