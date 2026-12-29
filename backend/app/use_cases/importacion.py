"""Importación de clientes y compras desde filas ya leídas."""

import logging
import uuid
from datetime import UTC, datetime

from sqlalchemy import Connection

from app.domain import importacion as reglas
from app.domain import telefono as tel
from app.domain.importacion import ErrorArchivo, ErrorFila
from app.lectores import tabular
from app.repositories import clientes, compras, importacion

log = logging.getLogger("minicrm.importacion")


def importar(conn: Connection, tipo: str, nombre: str, contenido: bytes, confirmar: bool) -> dict:
    """Con confirmar=False hace el mismo proceso y deshace los cambios (vista previa)."""
    identificador = uuid.uuid4().hex[:12]
    try:
        filas = tabular.leer(nombre, contenido)
        if len(filas) < 2:
            raise ErrorArchivo("IMP-E-VACIO", "El archivo no tiene filas de datos bajo la cabecera.")
        columnas, ignoradas = reglas.mapear_encabezados(tipo, filas[0][1])
    except ErrorArchivo as error:
        log.info("importacion=%s tipo=%s codigo=%s", identificador, tipo, error.codigo)
        raise

    punto = conn.begin_nested()
    importacion.bloquear(conn)
    procesar = _Clientes(conn) if tipo == "clientes" else _Compras(conn)
    ahora = datetime.now(UTC)
    totales = {"filas": len(filas) - 1, "creadas": 0, "actualizadas": 0, "omitidas": 0, "fallidas": 0}
    detalle = []

    for numero, valores in filas[1:]:
        try:
            datos = reglas.convertir_fila(tipo, columnas, valores, ahora)
            accion, codigo, mensaje = procesar.fila(datos)
            campo = None
        except ErrorFila as error:
            accion, codigo, mensaje, campo = "error", error.codigo, error.mensaje, error.campo
        totales[{"crear": "creadas", "actualizar": "actualizadas", "omitir": "omitidas", "error": "fallidas"}[accion]] += 1
        if accion != "crear":
            detalle.append({"fila": numero, "accion": accion, "codigo": codigo, "campo": campo, "mensaje": mensaje})

    if confirmar:
        punto.commit()
    else:
        punto.rollback()

    if totales["fallidas"] == 0:
        codigo, mensaje = "IMP-OK", "Todas las filas son correctas."
    elif totales["fallidas"] < totales["filas"]:
        codigo, mensaje = "IMP-PARCIAL", "Algunas filas tienen errores y no se guardan."
    else:
        codigo, mensaje = "IMP-SIN-FILAS-VALIDAS", "Ninguna fila es válida: no se guarda nada."

    # Solo identificadores, números y códigos: nunca el contenido de las celdas.
    log.info(
        "importacion=%s tipo=%s confirmado=%s codigo=%s %s",
        identificador,
        tipo,
        confirmar,
        codigo,
        " ".join(f"{clave}={valor}" for clave, valor in totales.items()),
    )
    for linea in detalle:
        if linea["accion"] == "error":
            log.info(
                "importacion=%s fila=%s campo=%s codigo=%s",
                identificador,
                linea["fila"],
                linea["campo"] or "-",
                linea["codigo"],
            )

    return {
        "importacion_id": identificador,
        "tipo": tipo,
        "confirmado": confirmar,
        "codigo": codigo,
        "mensaje": mensaje,
        "totales": totales,
        "columnas_ignoradas": ignoradas,
        "filas": detalle,
    }


def _telefono(valor: str | None) -> str:
    return tel.normalizar(valor) if valor else ""


def _email(valor: str | None) -> str:
    return valor.casefold() if valor else ""


class _Indice:
    """Clientes en memoria, comparados por email o teléfono exactos."""

    def __init__(self, conn: Connection):
        self.conn = conn
        self.clientes: dict[int, dict] = {}
        self.emails: dict[str, set[int]] = {}
        self.telefonos: dict[str, set[int]] = {}
        self.nombres: set[tuple[str, str]] = set()
        for cliente in importacion.clientes_existentes(conn):
            self.anotar(cliente)

    def anotar(self, cliente: dict) -> None:
        anterior = self.clientes.get(cliente["id"])
        if anterior:
            self.emails.get(_email(anterior["email"]), set()).discard(cliente["id"])
            self.telefonos.get(_telefono(anterior["telefono"]), set()).discard(cliente["id"])
        self.clientes[cliente["id"]] = cliente
        for indice, clave in ((self.emails, _email(cliente["email"])), (self.telefonos, _telefono(cliente["telefono"]))):
            if clave:
                indice.setdefault(clave, set()).add(cliente["id"])
        self.nombres.add((cliente["nombre"].casefold(), cliente["apellidos"].casefold()))

    def buscar(self, email: str | None, telefono: str | None) -> dict | None:
        """Un único cliente entre los que coinciden por cualquiera de los dos datos."""
        ids = self.emails.get(_email(email), set()) | self.telefonos.get(_telefono(telefono), set())
        if len(ids) > 1:
            raise ErrorFila(
                "FILA-E-CONFLICTO",
                "El email o el teléfono corresponden a más de un cliente",
                "email" if email else "telefono",
            )
        return self.clientes[next(iter(ids))] if ids else None


class _Clientes:
    def __init__(self, conn: Connection):
        self.indice = _Indice(conn)

    def fila(self, datos: dict) -> tuple[str, str | None, str | None]:
        conn = self.indice.conn
        email, telefono = datos["email"], datos["telefono"]
        if not email and not telefono:
            if (datos["nombre"].casefold(), datos["apellidos"].casefold()) in self.indice.nombres:
                return "omitir", "FILA-O-MISMO-NOMBRE", "Sin contacto y ya existe un cliente con ese nombre y apellidos"
            self.indice.anotar(clientes.crear(conn, datos))
            return "crear", None, None

        actual = self.indice.buscar(email, telefono)
        if actual is None:
            self.indice.anotar(clientes.crear(conn, datos))
            return "crear", None, None

        # Una celda vacía no borra; un cambio solo de formato no cuenta.
        cambios = {c: datos[c] for c in ("nombre", "apellidos") if datos[c] != actual[c]}
        if email and _email(email) != _email(actual["email"]):
            cambios["email"] = email
        if telefono and _telefono(telefono) != _telefono(actual["telefono"]):
            cambios["telefono"] = telefono
        if not cambios:
            return "omitir", "FILA-O-SIN-CAMBIOS", "El cliente ya estaba igual"
        self.indice.anotar(clientes.modificar(conn, actual["id"], cambios))
        return "actualizar", "FILA-ACTUALIZADA", f"Se actualiza un cliente existente: {', '.join(cambios)}"


class _Compras:
    def __init__(self, conn: Connection):
        self.indice = _Indice(conn)
        self.previas: dict[int, list] = {}

    def fila(self, datos: dict) -> tuple[str, str | None, str | None]:
        conn = self.indice.conn
        email, telefono, fecha = datos.pop("email"), datos.pop("telefono"), datos.pop("fecha")
        if not email and not telefono:
            raise ErrorFila("FILA-E-SIN-CONTACTO", "Falta el email o el teléfono del cliente", "email")
        cliente = self.indice.buscar(email, telefono)
        if cliente is None:
            raise ErrorFila(
                "FILA-E-SIN-CLIENTE",
                "No hay ningún cliente con ese email o teléfono",
                "email" if email else "telefono",
            )

        cliente_id = cliente["id"]
        if cliente_id not in self.previas:
            self.previas[cliente_id] = importacion.compras_de(conn, cliente_id)
        descripcion = datos["descripcion"].casefold()
        dia = fecha.date() if fecha else None
        for otra_descripcion, otro_importe, otra_fecha in self.previas[cliente_id]:
            if (
                otra_descripcion.casefold() == descripcion
                and otro_importe == datos["importe"]
                and (dia is None or otra_fecha.astimezone(reglas.ZONA).date() == dia)
            ):
                return "omitir", "FILA-O-REPETIDA", "Esa compra ya está registrada"

        if fecha:
            datos["fecha_compra"] = fecha
        nueva = compras.crear(conn, cliente_id, datos)
        self.previas[cliente_id].append((nueva["descripcion"], nueva["importe"], nueva["fecha_compra"]))
        return "crear", None, None
