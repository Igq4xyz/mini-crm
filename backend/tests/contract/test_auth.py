import pytest
from sqlalchemy import text

from conftest import PASSWORD


@pytest.mark.parametrize(
    "metodo, ruta",
    [
        ("get", "/api/auth/session"),
        ("get", "/api/clientes"),
        ("post", "/api/clientes"),
        ("get", "/api/clientes/1"),
        ("put", "/api/clientes/1"),
        ("delete", "/api/clientes/1"),
        ("get", "/api/clientes/1/compras"),
        ("post", "/api/clientes/1/compras"),
        ("get", "/api/compras/1"),
        ("put", "/api/compras/1"),
        ("delete", "/api/compras/1"),
    ],
)
def test_sin_sesion_se_rechaza(anonimo, metodo, ruta):
    respuesta = anonimo.request(metodo, ruta, json={} if metodo in ("post", "put") else None)
    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["code"] == "unauthorized"


def test_cookie_protegida(client, db):
    respuesta = client.post("/api/auth/login", json={"username": "jefe", "password": PASSWORD})
    cookie = respuesta.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie and "secure" not in cookie
    with db.connect() as conn:
        guardados = conn.execute(text("SELECT token_hash FROM sesiones")).scalars().all()
        password_hash = conn.scalar(text("SELECT password_hash FROM usuarios"))
    assert client.cookies["crm_session"] not in guardados
    assert PASSWORD not in password_hash


def test_credenciales_incorrectas_dan_el_mismo_mensaje(client):
    mala = client.post("/api/auth/login", json={"username": "jefe", "password": "no"})
    otro = client.post("/api/auth/login", json={"username": "otro", "password": PASSWORD})
    assert mala.status_code == otro.status_code == 401
    assert mala.json() == otro.json()


def test_sin_cuenta_configurada_no_se_entra(anonimo):
    respuesta = anonimo.post("/api/auth/login", json={"username": "jefe", "password": ""})
    assert respuesta.status_code == 401


def test_limite_de_intentos(client):
    for _ in range(5):
        assert client.post("/api/auth/login", json={"username": "jefe", "password": "no"}).status_code == 401
    bloqueado = client.post("/api/auth/login", json={"username": "jefe", "password": PASSWORD})
    assert bloqueado.status_code == 429


def test_logout_invalida_la_sesion_en_el_servidor(client):
    token = client.cookies["crm_session"]
    assert client.get("/api/auth/session").json() == {"username": "jefe"}
    assert client.post("/api/auth/logout").status_code == 204
    client.cookies.set("crm_session", token)
    assert client.get("/api/clientes").status_code == 401


@pytest.mark.parametrize("columna, horas", [("ultimo_uso", 9), ("creada", 25)])
def test_sesion_caducada(client, db, columna, horas):
    with db.begin() as conn:
        conn.execute(text(f"UPDATE sesiones SET {columna} = now() - make_interval(hours => {horas})"))
    assert client.get("/api/clientes").status_code == 401


def test_origen_ajeno_se_rechaza(client):
    datos = {"nombre": "Ana", "apellidos": "Gil"}
    ajeno = client.post("/api/clientes", json=datos, headers={"Origin": "http://otro.example"})
    propio = client.post("/api/clientes", json=datos, headers={"Origin": "http://testserver"})
    assert ajeno.status_code == 403
    assert propio.status_code == 201


def test_cuerpo_que_no_se_declara_json_se_rechaza(client):
    respuesta = client.post(
        "/api/clientes", content='{"nombre":"Ana","apellidos":"Gil"}', headers={"Content-Type": "text/plain"}
    )
    assert respuesta.status_code in (400, 422)
    assert client.get("/api/clientes").json()["total"] == 0
