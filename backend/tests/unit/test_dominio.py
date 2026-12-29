from decimal import Decimal

import pytest

from app.domain import clientes, compras, telefono


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("+34 600-000.000", "600000000"),
        ("(+34) 600 000 000", "600000000"),
        ("600 000 000", "600000000"),
        ("0034600000000", "0034600000000"),
        ("34600000000", "34600000000"),
        ("+33 612", "+33612"),
        ("+34", ""),
    ],
)
def test_normalizar_telefono(entrada, esperado):
    assert telefono.normalizar(entrada) == esperado


@pytest.mark.parametrize("valor", ["abc", "600x", "+-()"])
def test_telefono_no_valido(valor):
    with pytest.raises(ValueError):
        clientes.telefono_opcional(valor)


def test_campos_se_recortan_y_vacio_es_none():
    assert clientes.nombre("  Ana ") == "Ana"
    assert clientes.telefono_opcional("   ") is None
    assert clientes.email("") is None


@pytest.mark.parametrize("valor", ["", "   ", None, "a" * 101, "a\x00b", 5])
def test_nombre_no_valido(valor):
    with pytest.raises(ValueError):
        clientes.nombre(valor)


@pytest.mark.parametrize("valor", ["ana", "ana@", "@x.es", "a b@x.es", "ana@x"])
def test_email_no_valido(valor):
    with pytest.raises(ValueError):
        clientes.email(valor)


@pytest.mark.parametrize("valor", ["0", "0.00", "12.5", "99999999.99"])
def test_importe_valido(valor):
    assert compras.importe(valor) == Decimal(valor)


@pytest.mark.parametrize("valor", ["-1", "-0.01", "1.234", "100000000", "1,5", "NaN", "1e3", "", 12.5, None])
def test_importe_no_valido(valor):
    with pytest.raises(ValueError):
        compras.importe(valor)
