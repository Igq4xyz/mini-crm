from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.domain import importacion as reglas
from app.domain.importacion import ErrorArchivo, ErrorFila

AHORA = datetime(2026, 6, 15, 10, 0, tzinfo=UTC)


@pytest.mark.parametrize("titulo", ["Telefono", "TELÉFONO", "tel", "Telf", "TELF.", "  tlf ", "Móvil"])
def test_alias_de_telefono(titulo):
    columnas, _ = reglas.mapear_encabezados("clientes", ["NOMBRE", "apellidos", titulo])
    assert columnas["telefono"] == 2


def test_otros_alias_y_columnas_ignoradas():
    columnas, ignoradas = reglas.mapear_encabezados(
        "compras", ["E-Mail", "Concepto", "Importe (€)", "Fecha_de_compra", "Notas", ""]
    )
    assert columnas == {"email": 0, "descripcion": 1, "importe": 2, "fecha": 3}
    assert ignoradas == ["E"]


@pytest.mark.parametrize(
    ("tipo", "cabecera", "faltan"),
    [
        ("clientes", ["Nombre", "Tel"], {"apellidos"}),
        ("clientes", ["Ana", "Pérez"], {"nombre", "apellidos"}),
        ("compras", ["Descripcion", "Importe"], {"email", "telefono"}),
    ],
)
def test_campos_obligatorios(tipo, cabecera, faltan):
    with pytest.raises(ErrorArchivo) as error:
        reglas.mapear_encabezados(tipo, cabecera)
    assert error.value.codigo == "IMP-E-CAMPOS"
    assert set(error.value.campos) == faltan


def test_dos_columnas_para_el_mismo_campo():
    with pytest.raises(ErrorArchivo) as error:
        reglas.mapear_encabezados("clientes", ["Nombre", "Apellidos", "Tel", "Telefono"])
    assert error.value.codigo == "IMP-E-COLUMNA-DUPLICADA"


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("12,50", "12.50"),
        ("1.234,5", "1234.50"),
        ("12.50", "12.50"),
        (" 7 € ", "7"),
        (12.5, "12.50"),
        (3, "3.00"),
        (0.1 + 0.2, "0.30"),
    ],
)
def test_importes_admitidos(entrada, esperado):
    assert reglas._importe(entrada) == Decimal(esperado)


@pytest.mark.parametrize("entrada", ["1,234.56", "1.234", "12,345", "-1,00", "-3", -2, 1.005, "abc", "", None, True])
def test_importes_rechazados(entrada):
    with pytest.raises(ValueError):
        reglas._importe(entrada)


@pytest.mark.parametrize("entrada", ["14/03/2025", "14-03-2025", "2025-03-14", datetime(2025, 3, 14)])
def test_fecha_sin_hora_queda_a_mediodia_de_madrid(entrada):
    fecha = reglas.fecha_compra(entrada, AHORA)
    assert (fecha.date().isoformat(), fecha.hour, fecha.tzinfo) == ("2025-03-14", 12, reglas.ZONA)


def test_fecha_vacia_futura_e_ilegible():
    assert reglas.fecha_compra("  ", AHORA) is None
    assert reglas.fecha_compra("15/06/2026", AHORA).day == 15  # hoy se admite
    with pytest.raises(ErrorFila) as error:
        reglas.fecha_compra("16/06/2026", AHORA)
    assert error.value.codigo == "FILA-E-FECHA-FUTURA"
    for mala in ("31/02/2025", "03/14/2025", 45000, "14/03/25"):
        with pytest.raises(ValueError):
            reglas.fecha_compra(mala, AHORA)


def test_telefono_numerico_de_excel():
    datos = reglas.convertir_fila(
        "clientes", {"nombre": 0, "apellidos": 1, "telefono": 2}, ["Ana", "Ruiz", 600111222.0], AHORA
    )
    assert datos == {"nombre": "Ana", "apellidos": "Ruiz", "telefono": "600111222", "email": None}
