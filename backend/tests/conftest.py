"""Base de datos de pruebas aislada."""

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from app.repositories import acceso
from app.repositories.db import engine
from app.security.limiter import limitador
from app.security.passwords import hash_password, nuevo_token

# Contraseña aleatoria en cada ejecución: nada fijo en el repositorio.
PASSWORD = nuevo_token()


@pytest.fixture(scope="session")
def esquema():
    if not os.environ.get("DB_NAME", "").endswith("_test"):
        pytest.exit("Las pruebas solo se ejecutan contra una base de datos terminada en _test")
    command.upgrade(Config(str(Path(__file__).parents[1] / "alembic.ini")), "head")


@pytest.fixture
def db(esquema):
    with engine().begin() as conn:
        conn.execute(text("TRUNCATE sesiones, usuarios, compras, clientes RESTART IDENTITY"))
    limitador.reiniciar()
    return engine()


@pytest.fixture
def anonimo(db):
    return TestClient(app)


@pytest.fixture
def client(db):
    with db.begin() as conn:
        acceso.guardar_usuario(conn, "jefe", hash_password(PASSWORD))
    cliente = TestClient(app)
    assert cliente.post("/api/auth/login", json={"username": "jefe", "password": PASSWORD}).status_code == 204
    return cliente


@pytest.fixture
def nuevo_cliente(client):
    def crear(nombre="Ana", apellidos="Pérez", **extra):
        respuesta = client.post("/api/clientes", json={"nombre": nombre, "apellidos": apellidos, **extra})
        assert respuesta.status_code == 201, respuesta.text
        return respuesta.json()

    return crear


@pytest.fixture
def nueva_compra(client):
    def crear(cliente_id, descripcion="Pedido", importe="10.00"):
        respuesta = client.post(
            f"/api/clientes/{cliente_id}/compras", json={"descripcion": descripcion, "importe": importe}
        )
        assert respuesta.status_code == 201, respuesta.text
        return respuesta.json()

    return crear
