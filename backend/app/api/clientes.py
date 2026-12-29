"""Rutas de clientes y búsqueda."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.api.deps import Conn, Id, Page, sesion
from app.api.schemas import Cliente, ClienteEntrada, Pagina
from app.config import PAGE_SIZE
from app.use_cases import clientes

router = APIRouter(prefix="/api/clientes", dependencies=[Depends(sesion)])


@router.get("", response_model=Pagina[Cliente])
def listar(
    conn: Conn,
    page: Page = 1,
    nombre: Annotated[str | None, Query(max_length=250)] = None,
    telefono: Annotated[str | None, Query(max_length=30)] = None,
):
    nombre = (nombre or "").strip()
    telefono = (telefono or "").strip()
    if nombre and telefono:
        raise HTTPException(422, "Busca por nombre o por teléfono, no por ambos")
    if "\x00" in nombre + telefono:
        raise HTTPException(422, "La búsqueda contiene caracteres no válidos")
    items, total = clientes.listar(conn, page, nombre or None, telefono or None)
    return {"items": items, "page": page, "page_size": PAGE_SIZE, "total": total}


@router.post("", status_code=201, response_model=Cliente)
def crear(datos: ClienteEntrada, conn: Conn):
    return clientes.crear(conn, datos.model_dump())


@router.get("/{cliente_id}", response_model=Cliente)
def obtener(cliente_id: Id, conn: Conn):
    return clientes.obtener(conn, cliente_id)


@router.put("/{cliente_id}", response_model=Cliente)
def modificar(cliente_id: Id, datos: ClienteEntrada, conn: Conn):
    return clientes.modificar(conn, cliente_id, datos.model_dump())


@router.delete("/{cliente_id}", status_code=204)
def eliminar(cliente_id: Id, conn: Conn) -> Response:
    clientes.eliminar(conn, cliente_id)
    return Response(status_code=204)
