"""Aplicación FastAPI."""

import logging
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from sqlalchemy import text

from app.api import auth, clientes, compras, errors, importaciones
from app.api.deps import Conn

# Sin este manejador, los mensajes informativos de la aplicación no se muestran.
_log = logging.getLogger("minicrm")
_salida = logging.StreamHandler()
_salida.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
_log.addHandler(_salida)
_log.setLevel(logging.INFO)

app = FastAPI(title="Mini CRM", docs_url=None, redoc_url=None, openapi_url=None)
errors.registrar(app)


@app.middleware("http")
async def proteger(request: Request, call_next):
    origin = request.headers.get("origin")
    if request.method not in ("GET", "HEAD", "OPTIONS") and origin is not None:
        if urlsplit(origin).netloc != request.headers.get("host"):
            return errors.respuesta(403, "Origen no permitido")
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/health")
def health(conn: Conn) -> dict[str, str]:
    conn.execute(text("SELECT 1"))
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(clientes.router)
app.include_router(compras.router)
app.include_router(importaciones.router)
