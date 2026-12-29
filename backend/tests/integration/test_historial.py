from sqlalchemy import text


def test_aislado_ordenado_y_paginado(client, nuevo_cliente, nueva_compra):
    uno, otro = nuevo_cliente(), nuevo_cliente(nombre="Otro")
    url = f"/api/clientes/{uno['id']}/compras"
    assert client.get(url).json()["items"] == []
    ids = [nueva_compra(uno["id"])["id"] for _ in range(6)]
    ajena = nueva_compra(otro["id"])["id"]

    primera = client.get(url).json()
    segunda = client.get(url, params={"page": 2}).json()
    vistos = [c["id"] for c in primera["items"] + segunda["items"]]
    assert vistos == ids[::-1]
    assert ajena not in vistos
    assert primera["total"] == 6 and len(primera["items"]) == 5


def test_fechas_iguales_orden_estable(client, db, nuevo_cliente, nueva_compra):
    cliente = nuevo_cliente()
    ids = [nueva_compra(cliente["id"])["id"] for _ in range(3)]
    with db.begin() as conn:
        conn.execute(text("UPDATE compras SET fecha_compra = '2026-01-01T00:00:00Z'"))
    items = client.get(f"/api/clientes/{cliente['id']}/compras").json()["items"]
    assert [c["id"] for c in items] == ids[::-1]


def test_cliente_inexistente(client):
    assert client.get("/api/clientes/999/compras").status_code == 404
