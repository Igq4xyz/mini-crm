// Historial de compras dentro de la ficha.

import { api } from './api.js';
import { altaCompra } from './compras.js';
import { el, formatEuros, formatFecha, intentar, paginador } from './ui.js';

export async function seccionCompras(clienteId) {
  const historial = el('div', { 'aria-live': 'polite' });
  const alta = el('div');

  async function cargar(page = 1) {
    const datos = await api(`/clientes/${clienteId}/compras?page=${page}`);
    if (!datos.items.length && page > 1) return cargar(page - 1);
    historial.replaceChildren(
      datos.items.length
        ? el('ul', { class: 'lista' }, ...datos.items.map((c) => el(
          'li',
          {},
          el('a', { href: `#/compras/${c.id}` }, c.descripcion),
          el('span', { class: 'detalle' }, `${formatEuros(c.importe)} · ${formatFecha(c.fecha_compra)}`),
        )))
        : el('p', {}, 'Sin compras registradas.'),
      paginador(datos, (p) => intentar(() => cargar(p))) ?? '',
    );
  }

  // Tras registrar, el formulario se vacía y la compra nueva aparece en la primera página.
  const nuevoFormulario = () => altaCompra(clienteId, async () => {
    alta.replaceChildren(nuevoFormulario());
    await cargar(1);
  });
  alta.append(nuevoFormulario());
  await cargar();

  return el('section', {}, el('h2', {}, 'Nueva compra'), alta, el('h2', {}, 'Historial de compras'), historial);
}
