// Alta, detalle, edición y borrado de compras.

import { api } from './api.js';
import { avisar, el, formatEuros, formatFecha, formulario, intentar } from './ui.js';

const campos = (compra = {}) => [
  { nombre: 'descripcion', etiqueta: 'Descripción', maxlength: 255, valor: compra.descripcion },
  { nombre: 'importe', etiqueta: 'Importe (€)', inputmode: 'decimal', valor: compra.importe?.replace('.', ',') },
];

// Se admite coma o punto decimal; el servidor valida el resto.
const cuerpo = ({ descripcion, importe }) => ({ descripcion, importe: importe.trim().replace(',', '.') });

export function altaCompra(clienteId, alGuardar) {
  return formulario({
    textoBoton: 'Registrar compra',
    campos: campos(),
    enviar: async (datos) => {
      await api(`/clientes/${clienteId}/compras`, { method: 'POST', body: cuerpo(datos) });
      avisar('Compra registrada.');
      await alGuardar();
    },
  });
}

async function eliminar(compra) {
  if (!window.confirm(`¿Eliminar la compra "${compra.descripcion}" de ${formatEuros(compra.importe)}?`)) return;
  await api(`/compras/${compra.id}`, { method: 'DELETE' });
  avisar('Compra eliminada.');
  location.hash = `#/clientes/${compra.cliente_id}`;
}

export async function vistaCompra(id) {
  const compra = await api(`/compras/${id}`);
  return el(
    'section',
    {},
    el('p', {}, el('a', { href: `#/clientes/${compra.cliente_id}` }, '← Ficha del cliente')),
    el('h1', {}, compra.descripcion),
    el(
      'dl',
      { class: 'panel' },
      el('dt', {}, 'Importe'), el('dd', {}, formatEuros(compra.importe)),
      el('dt', {}, 'Fecha'), el('dd', {}, formatFecha(compra.fecha_compra)),
      el('dt', {}, 'Actualizada'), el('dd', {}, formatFecha(compra.fecha_actualizacion)),
    ),
    el(
      'div',
      { class: 'acciones' },
      el('a', { href: `#/compras/${id}/editar`, class: 'boton' }, 'Modificar'),
      el('button', { type: 'button', class: 'peligro', onclick: () => intentar(() => eliminar(compra)) }, 'Eliminar compra'),
    ),
  );
}

export async function vistaEditarCompra(id) {
  const compra = await api(`/compras/${id}`);
  return el(
    'section',
    {},
    el('h1', {}, 'Modificar compra'),
    formulario({
      textoBoton: 'Guardar',
      cancelar: `#/compras/${id}`,
      campos: campos(compra),
      enviar: async (datos) => {
        await api(`/compras/${id}`, { method: 'PUT', body: cuerpo(datos) });
        avisar('Compra guardada.');
        location.hash = `#/compras/${id}`;
      },
    }),
  );
}
