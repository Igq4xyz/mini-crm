def test_ciclo_completo(client, nuevo_cliente):
    cliente = nuevo_cliente(telefono="600 000 000", email="ana@example.com")
    assert cliente["fecha_creacion"]
    url = f"/api/clientes/{cliente['id']}"
    assert client.get(url).json() == cliente

    cambiado = client.put(url, json={"nombre": "Ana María", "apellidos": "Pérez"}).json()
    assert cambiado["nombre"] == "Ana María"
    assert cambiado["telefono"] is None
    assert cambiado["fecha_creacion"] == cliente["fecha_creacion"]
    assert cambiado["fecha_actualizacion"] > cliente["fecha_actualizacion"]

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.put(url, json={"nombre": "A", "apellidos": "B"}).status_code == 404


def test_errores_por_campo(client):
    respuesta = client.post("/api/clientes", json={"nombre": " ", "email": "mal", "fecha_creacion": "2020-01-01"})
    assert respuesta.status_code == 422
    campos = respuesta.json()["error"]["fields"]
    assert set(campos) == {"nombre", "apellidos", "email", "fecha_creacion"}


def test_json_no_valido(client):
    respuesta = client.post("/api/clientes", content="{", headers={"Content-Type": "application/json"})
    assert respuesta.status_code == 400


def test_paginacion_y_orden(client, nuevo_cliente):
    assert client.get("/api/clientes").json() == {"items": [], "page": 1, "page_size": 5, "total": 0}
    ids = [nuevo_cliente(nombre=f"C{i}")["id"] for i in range(6)]
    primera = client.get("/api/clientes").json()
    segunda = client.get("/api/clientes?page=2").json()
    assert [c["id"] for c in primera["items"]] == ids[:0:-1]
    assert [c["id"] for c in segunda["items"]] == ids[:1]
    assert primera["total"] == 6
    assert client.get("/api/clientes?page=9").json()["items"] == []
    assert client.get("/api/clientes?page=0").status_code == 422


def test_identificador_no_valido(client):
    assert client.get("/api/clientes/abc").status_code == 422
    assert client.get(f"/api/clientes/{2**70}").status_code == 422
