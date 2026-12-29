// Arranque y navegación por fragmento (#/...).

import { api } from './api.js';
import { salir, vistaAcceso } from './auth.js';
import { criterio } from './busqueda.js';
import { vistaFicha, vistaFormularioCliente, vistaListado } from './clientes.js';
import { vistaCompra, vistaEditarCompra } from './compras.js';
import { vistaImportar } from './importacion.js';
import { avisar, el, intentar } from './ui.js';

const vista = document.getElementById('vista');
const cabecera = document.getElementById('cabecera');

const RUTAS = [
  [/^#\/clientes$/, () => vistaListado()],
  [/^#\/importar$/, () => vistaImportar()],
  [/^#\/clientes\/nuevo$/, () => vistaFormularioCliente()],
  [/^#\/clientes\/(\d+)$/, (id) => vistaFicha(id)],
  [/^#\/clientes\/(\d+)\/editar$/, (id) => vistaFormularioCliente(id)],
  [/^#\/compras\/(\d+)$/, (id) => vistaCompra(id)],
  [/^#\/compras\/(\d+)\/editar$/, (id) => vistaEditarCompra(id)],
];

let autenticado = false;
let navegacion = 0;

function mostrarAcceso() {
  autenticado = false;
  navegacion += 1;
  cabecera.hidden = true;
  Object.assign(criterio, { campo: 'nombre', texto: '', page: 1 });
  vista.replaceChildren(vistaAcceso(entrar));
}

function entrar() {
  autenticado = true;
  cabecera.hidden = false;
  mostrarRuta();
}

async function mostrarRuta() {
  if (!autenticado) return;
  const actual = ++navegacion;
  const ruta = RUTAS.find(([patron]) => patron.test(location.hash));
  if (!ruta) {
    location.replace('#/clientes');
    return;
  }
  const [patron, crear] = ruta;
  vista.replaceChildren(el('p', {}, 'Cargando…'));
  try {
    const nodo = await crear(...location.hash.match(patron).slice(1));
    if (actual === navegacion) vista.replaceChildren(nodo);
  } catch (error) {
    if (actual !== navegacion || error.status === 401) return;
    vista.replaceChildren(
      el('p', { class: 'error', role: 'alert' }, error.message),
      el('p', {}, el('a', { href: '#/clientes' }, 'Volver a clientes')),
    );
  }
}

window.addEventListener('hashchange', mostrarRuta);
window.addEventListener('sesion-caducada', () => {
  if (!autenticado) return;
  mostrarAcceso();
  avisar('Tu sesión ha caducado. Vuelve a entrar.', true);
});

document.getElementById('salir').addEventListener('click', () => intentar(async () => {
  await salir();
  mostrarAcceso();
}));

try {
  await api('/auth/session');
  entrar();
} catch (error) {
  mostrarAcceso();
  if (error.status !== 401) avisar(error.message, true);
}
