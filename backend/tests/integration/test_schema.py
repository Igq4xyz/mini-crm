import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError


def test_borrar_cliente_borra_sus_compras(client, db, nuevo_cliente, nueva_compra):
    uno, otro = nuevo_cliente(), nuevo_cliente()
    nueva_compra(uno["id"])
    nueva_compra(otro["id"])
    assert client.delete(f"/api/clientes/{uno['id']}").status_code == 204
    with db.connect() as conn:
        assert conn.execute(text("SELECT cliente_id FROM compras")).scalars().all() == [otro["id"]]


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO compras (cliente_id, descripcion, importe) VALUES (999, 'x', 1)",
        "INSERT INTO clientes (nombre, apellidos) VALUES ('  ', 'x')",
        "WITH c AS (INSERT INTO clientes (nombre, apellidos) VALUES ('a','b') RETURNING id) "
        "INSERT INTO compras (cliente_id, descripcion, importe) SELECT id, 'x', -1 FROM c",
    ],
)
def test_restricciones(db, sql):
    with pytest.raises(DBAPIError), db.begin() as conn:
        conn.execute(text(sql))


def test_indice_del_historial(db):
    with db.connect() as conn:
        indices = conn.execute(text("SELECT indexname FROM pg_indexes WHERE tablename = 'compras'")).scalars()
        assert "compras_cliente_recientes_idx" in set(indices)
