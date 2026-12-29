// Listado, ficha, alta, edición y borrado de clientes.

import { api } from './api.js';
import { buscador, criterio, parametros } from './busqueda.js';
import { seccionCompras } from './historial.js';
import { avisar, el, formatFecha, formulario, intentar, paginador } from './ui.js';

const CAMPOS = [
  { nombre: 'nombre', etiqueta: 'Nombre', maxlength: 100 },
  { nombre: 'apellidos', etiqueta: 'Apellidos', maxlength: 150 },
  { nombre: 'telefono', etiqueta: 'Teléfono (opcional)', type: 'tel', maxlength: 30 },
  { nombre: 'email', etiqueta: 'Email (opcional)', type: 'email', maxlength: 255 },
];

export async function vistaListado() {
  const resultados = el('div', { 'aria-live': 'polite' });
  let peticion = 0;

  // Descarta las respuestas pendientes y retira los resultados del criterio anterior.
  function invalidar() {
    peticion += 1;
    resultados.replaceChildren(el('p', {}, 'Cargando…'));
  }

  async function cargar() {
    invalidar();
    const actual = peticion;
    let datos;
    try {
      datos = await api(`/clientes?${parametros()}`);
    } catch (error) {
      if (actual !== peticion) return; // error de una búsqueda ya superada
      resultados.replaceChildren();
      throw error;
    }
    if (actual !== peticion) return; // llegó una búsqueda posterior
    if (!datos.items.length && criterio.page > 1) {
      criterio.page -= 1;
      return cargar();
    }
    const irA = (page) => { criterio.page = page; intentar(cargar); };
    const vacio = criterio.texto ? 'No hay coincidencias.' : 'Todavía no hay clientes.';
    resultados.replaceChildren(
      datos.items.length
        ? el('ul', { class: 'lista' }, ...datos.items.map((c) => el(
          'li',
          {},
          el('a', { href: `#/clientes/${c.id}` }, `${c.nombre} ${c.apellidos}`),
          el('span', { class: 'detalle' }, c.telefono ?? c.email ?? ''),
        )))
        : el('p', {}, vacio),
      paginador(datos, irA) ?? '',
    );
  }

  const vista = el(
    'section',
    {},
    el('h1', {}, 'Clientes'),
    el('div', { class: 'acciones' }, el('a', { href: '#/clientes/nuevo', class: 'boton' }, 'Nuevo cliente')),
    buscador({ alCambiar: invalidar, alBuscar: () => intentar(cargar) }),
    resultados,
  );
  await cargar();
  return vista;
}

export async function vistaFormularioCliente(id) {
  const cliente = id ? await api(`/clientes/${id}`) : {};
  return el(
    'section',
    {},
    el('h1', {}, id ? 'Modificar cliente' : 'Nuevo cliente'),
    formulario({
      textoBoton: 'Guardar',
      cancelar: id ? `#/clientes/${id}` : '#/clientes',
      campos: CAMPOS.map((campo) => ({ ...campo, valor: cliente[campo.nombre] })),
      enviar: async (datos) => {
        const guardado = await api(id ? `/clientes/${id}` : '/clientes', { method: id ? 'PUT' : 'POST', body: datos });
        // Un alta nueva es la más reciente: se vuelve a la primera página.
        if (!id) Object.assign(criterio, { texto: '', page: 1 });
        avisar('Cliente guardado.');
        location.hash = `#/clientes/${guardado.id}`;
      },
    }),
  );
}

async function eliminar(cliente) {
  const { total } = await api(`/clientes/${cliente.id}/compras`);
  const compras = total === 1 ? '1 compra' : `${total} compras`;
  if (!window.confirm(`¿Eliminar a ${cliente.nombre} ${cliente.apellidos}? También se borrarán ${compras}. No se puede deshacer.`)) return;
  await api(`/clientes/${cliente.id}`, { method: 'DELETE' });
  avisar('Cliente eliminado.');
  location.hash = '#/clientes';
}

export async function vistaFicha(id) {
  const cliente = await api(`/clientes/${id}`);
  return el(
    'section',
    {},
    el('p', {}, el('a', { href: '#/clientes' }, '← Clientes')),
    el('h1', {}, `${cliente.nombre} ${cliente.apellidos}`),
    el(
      'dl',
      { class: 'panel' },
      el('dt', {}, 'Teléfono'), el('dd', {}, cliente.telefono ?? '—'),
      el('dt', {}, 'Email'), el('dd', {}, cliente.email ?? '—'),
      el('dt', {}, 'Alta'), el('dd', {}, formatFecha(cliente.fecha_creacion)),
      el('dt', {}, 'Actualizado'), el('dd', {}, formatFecha(cliente.fecha_actualizacion)),
    ),
    el(
      'div',
      { class: 'acciones' },
      el('a', { href: `#/clientes/${id}/editar`, class: 'boton' }, 'Modificar'),
      el('button', { type: 'button', class: 'peligro', onclick: () => intentar(() => eliminar(cliente)) }, 'Eliminar cliente'),
    ),
    await seccionCompras(cliente.id),
  );
}
