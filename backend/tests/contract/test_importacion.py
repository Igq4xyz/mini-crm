"""Contrato de POST /api/importaciones/{tipo} contra PostgreSQL desechable."""

import io
import logging
import zipfile
from datetime import datetime
from pathlib import Path

import openpyxl
from sqlalchemy import text

from app.lectores.tabular import MAX_BYTES

FIXTURES = Path(__file__).parents[1] / "fixtures"


def subir(client, tipo, contenido, nombre="datos.csv", confirmar=True):
    if isinstance(contenido, str):
        contenido = contenido.encode()
    return client.post(
        f"/api/importaciones/{tipo}?confirmar={str(confirmar).lower()}", files={"archivo": (nombre, contenido)}
    )


def ok(respuesta):
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def excel(*filas):
    libro = openpyxl.Workbook()
    for fila in filas:
        libro.active.append(fila)
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def consultar(db, sql):
    with db.connect() as conn:
        return [tuple(f) for f in conn.execute(text(sql))]


def codigos(resultado):
    return [(f["fila"], f["codigo"], f["campo"]) for f in resultado["filas"]]


def test_requiere_sesion(anonimo):
    assert subir(anonimo, "clientes", "Nombre;Apellidos\nA;B\n").status_code == 401


def test_origen_ajeno_rechazado(client):
    respuesta = client.post(
        "/api/importaciones/clientes",
        files={"archivo": ("d.csv", b"Nombre;Apellidos\nA;B\n")},
        headers={"Origin": "http://otro.example"},
    )
    assert respuesta.status_code == 403


def test_vista_previa_no_guarda_nada(client, db):
    csv = "Nombre;Apellidos;Tel\nAna;Ruiz;600000001\n"
    previa = ok(subir(client, "clientes", csv, confirmar=False))
    assert (previa["codigo"], previa["confirmado"], previa["totales"]["creadas"]) == ("IMP-OK", False, 1)
    assert consultar(db, "SELECT count(*) FROM clientes") == [(0,)]
    assert ok(subir(client, "clientes", csv))["totales"] == previa["totales"]
    assert consultar(db, "SELECT count(*) FROM clientes") == [(1,)]


def test_parcial_actualiza_sin_borrar_y_detecta_conflictos(client, db, nuevo_cliente):
    nuevo_cliente("Ana", "Ruiz", telefono="+34 600 000 001", email="ana@example.com")
    nuevo_cliente("Luis", "Gil", email="luis@example.com")
    resultado = ok(
        subir(
            client,
            "clientes",
            "NOMBRE,APELLIDOS,TELF,CORREO\n"
            "Ana María,Ruiz,600 000 001,\n"  # 2: actualiza por teléfono; email vacío se conserva
            "Luis,Gil,,LUIS@example.com\n"  # 3: igual, sin cambios
            "Eva,Sanz,600000001,luis@example.com\n"  # 4: cada dato es de un cliente distinto
            ",SinNombre,600000009,\n"  # 5
            "Nueva,Persona,,mal-email\n"  # 6
            "Nueva,Persona,600000002,\n",  # 7
        )
    )
    assert resultado["codigo"] == "IMP-PARCIAL"
    assert resultado["totales"] == {"filas": 6, "creadas": 1, "actualizadas": 1, "omitidas": 1, "fallidas": 3}
    assert codigos(resultado) == [
        (2, "FILA-ACTUALIZADA", None),
        (3, "FILA-O-SIN-CAMBIOS", None),
        (4, "FILA-E-CONFLICTO", "email"),
        (5, "FILA-E-OBLIGATORIO", "nombre"),
        (6, "FILA-E-VALOR", "email"),
    ]
    assert consultar(db, "SELECT nombre, telefono, email FROM clientes ORDER BY id") == [
        ("Ana María", "+34 600 000 001", "ana@example.com"),
        ("Luis", None, "luis@example.com"),
        ("Nueva", "600000002", None),
    ]


def test_sin_contacto_no_duplica(client, db):
    csv = "Nombre;Apellidos\nAna;Ruiz\nana;RUIZ\n"
    assert ok(subir(client, "clientes", csv))["totales"]["creadas"] == 1
    repetida = ok(subir(client, "clientes", csv))
    assert repetida["totales"]["omitidas"] == 2
    assert {f["codigo"] for f in repetida["filas"]} == {"FILA-O-MISMO-NOMBRE"}


def test_compras_con_fecha_duplicados_y_errores(client, db, nuevo_cliente):
    nuevo_cliente("Ana", "Ruiz", telefono="600000001", email="ana@example.com")
    nuevo_cliente("Eva", "Sanz", telefono="600000002")
    nuevo_cliente("Leo", "Sanz", telefono="600000002")
    csv = (
        "Email;Telefono;Concepto;Precio;Fecha\n"
        "ana@example.com;;Silla;1.234,50;14/03/2025\n"  # 2
        ";+34 600 000 001;silla;1234,50;14/03/2025\n"  # 3 repetida
        "ana@example.com;;Silla;1234,50;15/03/2025\n"  # 4 otro día
        ";600000002;Mesa;10;\n"  # 5 teléfono compartido
        "nadie@example.com;;Mesa;10;\n"  # 6
        ";;Mesa;10;\n"  # 7
        "ana@example.com;;Mesa;10;01/01/2999\n"  # 8
        "ana@example.com;;Mesa;=1+1;\n"  # 9
        "ana@example.com;;Lámpara;20;\n"  # 10 sin fecha
    )
    resultado = ok(subir(client, "compras", csv))
    assert resultado["totales"] == {"filas": 9, "creadas": 3, "actualizadas": 0, "omitidas": 1, "fallidas": 5}
    assert codigos(resultado) == [
        (3, "FILA-O-REPETIDA", None),
        (5, "FILA-E-CONFLICTO", "telefono"),
        (6, "FILA-E-SIN-CLIENTE", "email"),
        (7, "FILA-E-SIN-CONTACTO", "email"),
        (8, "FILA-E-FECHA-FUTURA", "fecha"),
        (9, "FILA-E-FORMULA", "importe"),
    ]
    filas = consultar(db, "SELECT descripcion, fecha_compra FROM compras ORDER BY id")
    assert [f[0] for f in filas] == ["Silla", "Silla", "Lámpara"]
    assert filas[0][1] == datetime.fromisoformat("2025-03-14T12:00:00+01:00")
    assert filas[2][1].year >= 2026

    # Reimportar no duplica, tampoco la compra sin fecha.
    repetida = ok(subir(client, "compras", csv))
    assert repetida["totales"]["creadas"] == 0
    assert repetida["totales"]["omitidas"] == 4
    assert consultar(db, "SELECT count(*) FROM compras") == [(3,)]


def test_xlsx_con_numeros_fechas_y_formulas(client, db):
    ok(subir(client, "clientes", excel(["Nombre", "Apellidos", "Tel"], ["Ana", "Ruiz", 600000001]), "c.xlsx"))
    libro = excel(
        ["Telefono", "Descripcion", "Importe", "Fecha"],
        [600000001, "Silla", 12.5, datetime(2025, 3, 14)],
        [None, None, None, None],
        [600000001, "Mesa", "=A1", None],
    )
    resultado = ok(subir(client, "compras", libro, "compras.XLSX"))
    assert resultado["codigo"] == "IMP-PARCIAL"
    assert codigos(resultado) == [(4, "FILA-E-FORMULA", "importe")]
    assert consultar(db, "SELECT c.telefono, p.importe::text FROM compras p JOIN clientes c ON c.id = cliente_id") == [
        ("600000001", "12.50")
    ]


def test_xls(client, db):
    for tipo in ("clientes", "compras"):
        contenido = (FIXTURES / f"{tipo}.xls").read_bytes()
        assert ok(subir(client, tipo, contenido, f"{tipo}.xls"))["codigo"] == "IMP-OK"
    assert consultar(db, "SELECT c.telefono, p.importe::text, p.fecha_compra::date::text "
                         "FROM compras p JOIN clientes c ON c.id = cliente_id") == [
        ("600000001", "12.50", "2025-03-14")
    ]


def test_csv_de_excel_en_windows_y_tabuladores(client, db):
    ok(subir(client, "clientes", "Nombre;Apellidos\nJosé;Muñoz\n".encode("cp1252")))
    ok(subir(client, "clientes", "Nombre\tApellidos\nIñaki\tPeña\n".encode("utf-16")))
    assert consultar(db, "SELECT nombre, apellidos FROM clientes ORDER BY id") == [("José", "Muñoz"), ("Iñaki", "Peña")]


def test_archivos_rechazados(client, db):
    zip_sin_libro = io.BytesIO()
    with zipfile.ZipFile(zip_sin_libro, "w") as z:
        z.writestr("otro.txt", "x")
    con_dtd = io.BytesIO()
    with zipfile.ZipFile(con_dtd, "w") as z:
        z.writestr("xl/workbook.xml", '<!DOCTYPE x [<!ENTITY a "a">]><x/>')
    valido = "Nombre;Apellidos\nAna;Ruiz\n"
    casos = [
        ("d.txt", valido.encode(), 415, "IMP-E-EXTENSION"),
        ("d.xlsm", valido.encode(), 415, "IMP-E-EXTENSION"),
        ("d.xlsx", valido.encode(), 422, "IMP-E-ILEGIBLE"),
        ("d.xls", valido.encode(), 422, "IMP-E-ILEGIBLE"),
        ("d.csv", excel(["Nombre"]), 422, "IMP-E-ILEGIBLE"),
        ("d.csv", b"\x00\x01\x02", 422, "IMP-E-ILEGIBLE"),
        ("d.csv", b'Nombre;Apellidos\n"sin cerrar;x\n', 422, "IMP-E-ILEGIBLE"),
        ("d.xlsx", zip_sin_libro.getvalue(), 422, "IMP-E-ILEGIBLE"),
        ("d.xlsx", con_dtd.getvalue(), 422, "IMP-E-ILEGIBLE"),
        ("d.xls", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1basura", 422, "IMP-E-ILEGIBLE"),
        ("d.csv", b"", 422, "IMP-E-VACIO"),
        ("d.csv", b"Nombre;Apellidos\n", 422, "IMP-E-VACIO"),
        ("d.csv", b"Ana;Ruiz\nEva;Sanz\n", 422, "IMP-E-CAMPOS"),
        ("d.csv", b"a" * (MAX_BYTES + 1), 413, "IMP-E-TAMANO"),
        ("d.csv", (valido + "Ana;Ruiz\n" * 2000).encode(), 422, "IMP-E-FILAS"),
    ]
    for nombre, contenido, estado, codigo in casos:
        respuesta = subir(client, "clientes", contenido, nombre)
        assert (respuesta.status_code, respuesta.json()["error"]["code"]) == (estado, codigo), (nombre, codigo)
    assert consultar(db, "SELECT count(*) FROM clientes") == [(0,)]


def test_limite_de_filas_exacto(client):
    csv = "Nombre;Apellidos;Tel\n" + "".join(f"N{i};A;7{i:08d}\n" for i in range(2000))
    assert ok(subir(client, "clientes", csv))["totales"]["creadas"] == 2000


def test_peticion_sin_archivo_o_tipo_desconocido(client):
    assert client.post("/api/importaciones/clientes").status_code == 422
    assert subir(client, "usuarios", "a;b\n").status_code == 422


def test_logs_sin_datos_personales(client, caplog):
    registro = logging.getLogger("minicrm")
    registro.addHandler(caplog.handler)
    try:
        ok(
            subir(
                client,
                "clientes",
                "Nombre;Apellidos;Email;Secreto\nZoraida;Quintanilla;zq@example.com;x\nWenceslao;;w@example.com;y\n",
                "clientes-de-Zoraida.csv",
            )
        )
    finally:
        registro.removeHandler(caplog.handler)
    salida = caplog.text
    assert "IMP-PARCIAL" in salida and "fila=3 campo=apellidos codigo=FILA-E-OBLIGATORIO" in salida
    for dato in ("Zoraida", "Quintanilla", "Wenceslao", "example.com", "Secreto"):
        assert dato not in salida
