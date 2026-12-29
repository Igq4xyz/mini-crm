"""Rutas de compras e historial."""

from fastapi import APIRouter, Depends, Response

from app.api.deps import Conn, Id, Page, sesion
from app.api.schemas import Compra, CompraEntrada, Pagina
from app.config import PAGE_SIZE
from app.use_cases import compras

router = APIRouter(prefix="/api", dependencies=[Depends(sesion)])


@router.get("/clientes/{cliente_id}/compras", response_model=Pagina[Compra])
def historial(cliente_id: Id, conn: Conn, page: Page = 1):
    items, total = compras.historial(conn, cliente_id, page)
    return {"items": items, "page": page, "page_size": PAGE_SIZE, "total": total}


@router.post("/clientes/{cliente_id}/compras", status_code=201, response_model=Compra)
def crear(cliente_id: Id, datos: CompraEntrada, conn: Conn):
    return compras.crear(conn, cliente_id, datos.model_dump())


@router.get("/compras/{compra_id}", response_model=Compra)
def obtener(compra_id: Id, conn: Conn):
    return compras.obtener(conn, compra_id)


@router.put("/compras/{compra_id}", response_model=Compra)
def modificar(compra_id: Id, datos: CompraEntrada, conn: Conn):
    return compras.modificar(conn, compra_id, datos.model_dump())


@router.delete("/compras/{compra_id}", status_code=204)
def eliminar(compra_id: Id, conn: Conn) -> Response:
    compras.eliminar(conn, compra_id)
    return Response(status_code=204)
