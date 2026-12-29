"""Ruta de importación de archivos."""

from typing import Literal

from fastapi import APIRouter, Depends, UploadFile

from app.api.deps import Conn, sesion
from app.lectores.tabular import MAX_BYTES
from app.use_cases import importacion

router = APIRouter(prefix="/api", dependencies=[Depends(sesion)])


@router.post("/importaciones/{tipo}")
def importar(tipo: Literal["clientes", "compras"], archivo: UploadFile, conn: Conn, confirmar: bool = False):
    # Se lee un byte de más para detectar el exceso sin cargar archivos enormes.
    contenido = archivo.file.read(MAX_BYTES + 1)
    return importacion.importar(conn, tipo, archivo.filename or "", contenido, confirmar)
