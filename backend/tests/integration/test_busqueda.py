import pytest


def nombres(client, **params):
    respuesta = client.get("/api/clientes", params=params)
    assert respuesta.status_code == 200, respuesta.text
    return {c["nombre"] for c in respuesta.json()["items"]}


def test_prefijo_de_nombre_o_apellidos(client, nuevo_cliente):
    nuevo_cliente(nombre="Aitor", apellidos="Perez Martinez")
    nuevo_cliente(nombre="Pereira", apellidos="Soto")
    nuevo_cliente(nombre="Luis", apellidos="Apereda")
    assert nombres(client, nombre="pere") == {"Aitor", "Pereira"}
    assert nombres(client, nombre="PEREZ M") == {"Aitor"}
    assert nombres(client, nombre="ait") == {"Aitor"}
    # Ni en mitad del campo, ni segundo apellido, ni nombre y apellidos juntos.
    assert nombres(client, nombre="itor") == set()
    assert nombres(client, nombre="martinez") == set()
    assert nombres(client, nombre="Aitor Perez") == set()


def test_acentos_se_distinguen_y_vacio_lista_todo(client, nuevo_cliente):
    nuevo_cliente(nombre="Marta", apellidos="García")
    nuevo_cliente(nombre="Luis", apellidos="Soto")
    assert nombres(client, nombre="GARCÍ") == {"Marta"}
    assert nombres(client, nombre="garci") == set()
    assert nombres(client, nombre="  ") == {"Marta", "Luis"}


@pytest.mark.parametrize("texto", ["%", "_", "\\"])
def test_comodines_son_texto(client, nuevo_cliente, texto):
    nuevo_cliente(nombre="Normal")
    nuevo_cliente(nombre=f"{texto}Raro")
    assert nombres(client, nombre=texto) == {f"{texto}Raro"}


@pytest.mark.parametrize("guardado", ["+34 600 111 222", "600-111-222"])
@pytest.mark.parametrize("buscado", ["+34600111222", "600111222", "600 111", "0111", "(+34) 600.111.222"])
def test_telefono_con_y_sin_prefijo(client, nuevo_cliente, guardado, buscado):
    nuevo_cliente(nombre="Eva", telefono=guardado)
    nuevo_cliente(nombre="Sin")
    assert nombres(client, telefono=buscado) == {"Eva"}


def test_telefono_exacto_excluye_los_parciales(client, nuevo_cliente):
    nuevo_cliente(nombre="Exacto", telefono="+34 600 111 222")
    nuevo_cliente(nombre="Igual", telefono="600111222")
    for i in range(5):
        nuevo_cliente(nombre=f"Largo{i}", telefono=f"600111222{i}")

    respuesta = client.get("/api/clientes", params={"telefono": "600111222"}).json()
    assert {c["nombre"] for c in respuesta["items"]} == {"Exacto", "Igual"}
    assert respuesta["total"] == 2
    assert client.get("/api/clientes", params={"telefono": "600111222", "page": 2}).json()["items"] == []
    # Sin coincidencia exacta, todas las parciales.
    assert client.get("/api/clientes", params={"telefono": "60011122"}).json()["total"] == 7


def test_telefono_respeta_el_orden_de_los_digitos(client, nuevo_cliente):
    nuevo_cliente(telefono="612345")
    assert nombres(client, telefono="234") == {"Ana"}
    assert nombres(client, telefono="243") == set()
    assert nombres(client, telefono="135") == set()


def test_telefono_solo_consulta_su_campo(client, nuevo_cliente):
    nuevo_cliente(nombre="600111222", apellidos="600111222", email="600111222@x.es", telefono="911")
    assert nombres(client, telefono="600111222") == set()
    assert nombres(client, telefono="+34") == set()


def test_no_se_admiten_los_dos_criterios(client):
    assert client.get("/api/clientes?nombre=a&telefono=1").status_code == 422
