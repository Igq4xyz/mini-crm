"""El comando de contraseña y el login aceptan los mismos límites."""

import pytest
from sqlalchemy import text

from app.config import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH
from app.security import admin


def fijar(monkeypatch, password):
    monkeypatch.setattr(admin.getpass, "getpass", lambda _: password)
    return admin.main()


@pytest.mark.parametrize("longitud", [PASSWORD_MIN_LENGTH, PASSWORD_MAX_LENGTH])
def test_lo_que_admite_el_comando_sirve_para_entrar(anonimo, monkeypatch, longitud):
    password = "a" * longitud
    assert fijar(monkeypatch, password) == 0
    respuesta = anonimo.post("/api/auth/login", json={"username": "jefe", "password": password})
    assert respuesta.status_code == 204


@pytest.mark.parametrize("longitud", [PASSWORD_MIN_LENGTH - 1, PASSWORD_MAX_LENGTH + 1])
def test_fuera_de_limites_no_se_guarda(db, monkeypatch, longitud):
    assert fijar(monkeypatch, "a" * longitud) == 1
    with db.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM usuarios")) == 0
