import os
import re

from playwright.sync_api import expect, sync_playwright

BASE = "http://frontend"
PASSWORD = os.environ["E2E_PASSWORD"]
problemas = []


def paso(texto):
    print("OK", texto, flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(locale="es-ES")
    page.on("pageerror", lambda e: problemas.append(f"pageerror: {e}"))
    page.on("console", lambda m: m.type == "error" and "status of 4" not in m.text and problemas.append(m.text))
    page.on("dialog", lambda d: (print("   diálogo:", d.message), d.accept()))

    def entrar(password):
        page.get_by_label("Usuario").fill("jefe")
        page.get_by_label("Contraseña").fill(password)
        page.get_by_role("button", name="Entrar").click()

    def boton(nombre):
        page.get_by_role("button", name=nombre, exact=True).click()

    def nuevo(nombre, apellidos, telefono=""):
        page.goto(BASE + "/#/clientes/nuevo")
        page.get_by_label("Nombre").fill(nombre)
        page.get_by_label("Apellidos").fill(apellidos)
        page.get_by_label("Teléfono (opcional)").fill(telefono)
        boton("Guardar")
        expect(page.get_by_role("heading", level=1)).to_have_text(f"{nombre} {apellidos}")

    page.goto(BASE)
    expect(page.locator("#cabecera")).to_be_hidden()
    entrar("incorrecta-incorrecta")
    expect(page.get_by_role("alert")).to_contain_text("incorrectos")
    entrar(PASSWORD)
    expect(page.get_by_role("heading", name="Clientes")).to_be_visible()
    expect(page.get_by_text("Todavía no hay clientes.")).to_be_visible()
    paso("acceso: rechazo y entrada")

    boton_nuevo = page.get_by_role("link", name="Nuevo cliente")
    boton_nuevo.click()
    boton("Guardar")
    expect(page.get_by_text("Campo obligatorio").first).to_be_visible()
    paso("errores por campo")

    nuevo("Marta", "García", "+34 600 111 222")
    for i in range(1, 6):
        nuevo(f"Cliente{i}", "Prueba")
    page.goto(BASE + "/#/clientes")
    items = page.locator("ul.lista li")
    expect(items).to_have_count(5)
    expect(items.first).to_contain_text("Cliente5")
    boton("Siguiente")
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Marta")
    paso("orden y paginación de clientes")

    # Desde la página 2, escribir actualiza sin pulsar nada y vuelve a la primera.
    caja = page.get_by_label("Buscar clientes")
    caja.press_sequentially("GARC", delay=60)
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Marta")
    expect(page.get_by_role("navigation", name="Paginación")).to_have_count(0)
    for _ in range(4):
        caja.press("Backspace")
    expect(items).to_have_count(5)
    expect(page.get_by_text("Página 1 de 2")).to_be_visible()
    caja.press_sequentially("arta")  # solo aparece en mitad del nombre
    expect(page.get_by_text("No hay coincidencias.")).to_be_visible()

    page.get_by_label("Buscar por").select_option("telefono")
    caja.fill("")
    caja.press_sequentially("600 11", delay=60)
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Marta")
    caja.fill("999999")
    expect(page.get_by_text("No hay coincidencias.")).to_be_visible()
    boton("Limpiar")
    expect(items).to_have_count(5)
    paso("búsqueda activa por nombre y teléfono")

    # Una respuesta atrasada no pisa la de una consulta posterior.
    page.get_by_label("Buscar por").select_option("nombre")
    expect(items).to_have_count(5)
    retenidas = []
    page.route(re.compile(r"nombre=Cli$"), lambda ruta: retenidas.append(ruta))
    with page.expect_request(re.compile(r"nombre=Cli$")):
        caja.fill("Cli")
    caja.fill("Mar")
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Marta")
    assert len(retenidas) == 1
    with page.expect_response(re.compile(r"nombre=Cli$")):
        retenidas[0].continue_()
    page.wait_for_timeout(300)
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Marta")
    page.unroute_all()
    paso("respuesta atrasada descartada")

    page.get_by_role("link", name="Marta García").click()
    expect(page.get_by_text("Sin compras registradas.")).to_be_visible()
    ficha = page.url

    page.get_by_label("Descripción").fill("Negativa")
    page.get_by_label("Importe (€)").fill("-1")
    boton("Registrar compra")
    expect(page.get_by_text("El importe no puede ser negativo")).to_be_visible()
    for i in range(1, 7):
        page.get_by_label("Descripción").fill(f"Pedido {i}")
        page.get_by_label("Importe (€)").fill(f"{i},50")
        boton("Registrar compra")
        expect(items.first).to_contain_text(f"Pedido {i}")
    expect(items).to_have_count(5)
    expect(items.first).to_contain_text("6,50")
    boton("Siguiente")
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("Pedido 1")
    page.screenshot(path="/e2e/ficha.png", full_page=True)
    paso("alta de compras e historial paginado")

    page.get_by_role("link", name="Pedido 1").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Pedido 1")
    page.get_by_role("link", name="Modificar").click()
    expect(page.get_by_label("Importe (€)")).to_have_value("1,50")
    page.get_by_label("Importe (€)").fill("0")
    boton("Guardar")
    expect(page.get_by_text(re.compile(r"0,00\s€"))).to_be_visible()
    boton("Eliminar compra")
    expect(page).to_have_url(ficha)
    expect(items).to_have_count(5)
    expect(page.get_by_role("navigation", name="Paginación")).to_have_count(0)
    paso("consulta, edición y borrado de compra")

    malicioso = '<img src=x onerror="window.inyectado=1">'
    page.get_by_role("link", name="Modificar").click()
    page.get_by_label("Nombre").fill(malicioso)
    boton("Guardar")
    expect(page.get_by_role("heading", level=1)).to_have_text(f"{malicioso} García")
    assert page.evaluate("window.inyectado") is None
    paso("edición de cliente y texto sin interpretar como HTML")

    boton("Eliminar cliente")
    expect(page.get_by_text("No hay coincidencias.")).to_be_visible()  # la búsqueda se conserva
    boton("Limpiar")
    expect(items).to_have_count(5)
    page.goto(ficha)
    expect(page.get_by_text("Cliente no encontrado")).to_be_visible()
    paso("borrado de cliente")

    page.set_viewport_size({"width": 360, "height": 740})
    page.goto(BASE + "/#/clientes")
    expect(items).to_have_count(5)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.screenshot(path="/e2e/movil.png", full_page=True)
    paso("pantalla estrecha sin desplazamiento horizontal")

    assert page.evaluate("localStorage.length + sessionStorage.length + document.cookie.length") == 0
    page.context.clear_cookies()
    page.get_by_role("link", name="Cliente5 Prueba").click()
    expect(page.get_by_role("button", name="Entrar")).to_be_visible()
    expect(page.get_by_text("Tu sesión ha caducado")).to_be_visible()
    paso("sesión perdida: vuelve al acceso")

    entrar(PASSWORD)
    page.set_viewport_size({"width": 1000, "height": 800})
    page.get_by_role("link", name="Importar").click()
    expect(page.get_by_role("heading", name="Importar datos")).to_be_visible()
    with page.expect_download() as plantilla:
        page.get_by_role("link", name="Descargar plantilla").click()
    assert open(plantilla.value.path(), encoding="utf-8-sig").read().startswith("Nombre;Apellidos;Telefono;Email")

    archivo = page.get_by_label(re.compile("^Archivo"))
    resultado = page.get_by_role("region", name="Resultado")

    def elegir(nombre, texto):
        archivo.set_input_files({"name": nombre, "mimeType": "text/csv", "buffer": texto.encode()})
        boton("Comprobar archivo")

    elegir("datos.txt", "x")
    expect(page.get_by_text("IMP-E-EXTENSION")).to_be_visible()
    elegir("datos.csv", "Nombre;Telf\nAna;1\n")
    expect(page.get_by_text("IMP-E-CAMPOS")).to_be_visible()
    elegir("datos.csv", "x" * (2 * 1024 * 1024 + 1))
    expect(page.get_by_text("IMP-E-TAMANO")).to_be_visible()

    # Más de 32 kB: comprueba que Nginx deja pasar los archivos de importación.
    relleno = "".join(f"Masivo{i};{'a' * 100};\n" for i in range(600))
    elegir("grande.csv", "NOMBRE;APELLIDOS;TELF\n" + relleno)
    expect(resultado).to_contain_text("Comprobación (todavía no se ha guardado nada)")
    expect(page.get_by_role("button", name="Importar 600 filas")).to_be_visible()

    elegir("clientes.csv", "Nombre;Apellidos;Telf;Correo\nImportada;Uno;611000111;uno@example.com\n;SinNombre;;\n")
    expect(resultado).to_contain_text("IMP-PARCIAL")
    expect(resultado).to_contain_text("Fila 3 · Error · FILA-E-OBLIGATORIO")
    boton("Importar 1 filas")
    expect(resultado).to_contain_text("Importación terminada")
    with page.expect_download() as informe:
        page.get_by_role("link", name="Descargar informe").click()
    contenido = open(informe.value.path(), encoding="utf-8-sig").read()
    assert "FILA-E-OBLIGATORIO" in contenido and "Importada" not in contenido
    paso("importación de clientes: errores, comprobación, confirmación e informe")

    page.get_by_label("Qué quieres importar").select_option("compras")
    expect(resultado).to_have_count(0)
    elegir("compras.csv", "Email;Concepto;Precio;Fecha\nuno@example.com;Lámpara importada;1.234,50;14/03/2025\n")
    boton("Importar 1 filas")
    expect(resultado).to_contain_text("IMP-OK")
    elegir("compras.csv", "Email;Concepto;Precio;Fecha\nuno@example.com;Lámpara importada;1.234,50;14/03/2025\n")
    expect(resultado).to_contain_text("FILA-O-REPETIDA")
    expect(page.get_by_role("button", name=re.compile("^Importar "))).to_have_count(0)
    page.screenshot(path="/e2e/importar.png", full_page=True)
    page.set_viewport_size({"width": 360, "height": 740})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.get_by_role("link", name="← Clientes").click()
    page.get_by_role("link", name="Importada Uno").click()
    expect(items).to_have_count(1)
    expect(items.first).to_contain_text("14 mar 2025")
    expect(items.first).to_contain_text(re.compile(r"1\.?234,50\s€"))
    paso("importación de compras con fecha histórica y sin duplicar")

    boton("Cerrar sesión")
    expect(page.get_by_role("button", name="Entrar")).to_be_visible()
    page.reload()
    expect(page.get_by_role("button", name="Entrar")).to_be_visible()
    paso("cierre de sesión")
    browser.close()

print("problemas de consola:", problemas or "ninguno")
raise SystemExit(1 if problemas else 0)
