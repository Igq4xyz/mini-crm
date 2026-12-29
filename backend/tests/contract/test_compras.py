def test_ciclo_completo(client, nuevo_cliente, nueva_compra):
    cliente = nuevo_cliente()
    compra = nueva_compra(cliente["id"], importe="12.5")
    assert compra["importe"] == "12.50"
    assert compra["cliente_id"] == cliente["id"]
    assert compra["fecha_compra"]
    url = f"/api/compras/{compra['id']}"
    assert client.get(url).json() == compra

    cambiada = client.put(url, json={"descripcion": "Cambio", "importe": "0"}).json()
    assert cambiada["importe"] == "0.00"
    assert cambiada["fecha_compra"] == compra["fecha_compra"]

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.get(f"/api/clientes/{cliente['id']}").status_code == 200


def test_rechazos(client, nuevo_cliente):
    cliente = nuevo_cliente()
    url = f"/api/clientes/{cliente['id']}/compras"
    negativo = client.post(url, json={"descripcion": "x", "importe": "-1"})
    assert negativo.status_code == 422
    assert "negativo" in negativo.json()["error"]["fields"]["importe"]
    for extra in ({"fecha_compra": "2020-01-01T00:00:00Z"}, {"cliente_id": 99}):
        assert client.post(url, json={"descripcion": "x", "importe": "1", **extra}).status_code == 422
    inexistente = client.post("/api/clientes/999/compras", json={"descripcion": "x", "importe": "1"})
    assert inexistente.status_code == 404
