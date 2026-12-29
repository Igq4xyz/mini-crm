// Buscador por nombre o teléfono, activo mientras se escribe.

import { el } from './ui.js';

// Espera tras la última pulsación antes de pedir resultados.
const ESPERA_MS = 250;

// El criterio se conserva al volver al listado; no se guarda en el navegador.
export const criterio = { campo: 'nombre', texto: '', page: 1 };

/**
 * alCambiar: el criterio ha cambiado y los resultados visibles ya no valen.
 * alBuscar: hay que pedir los resultados del criterio actual.
 */
export function buscador({ alCambiar, alBuscar }) {
  const campo = el(
    'select',
    { name: 'campo' },
    el('option', { value: 'nombre' }, 'Nombre'),
    el('option', { value: 'telefono' }, 'Teléfono'),
  );
  campo.value = criterio.campo;
  const texto = el('input', { name: 'texto', type: 'search' });
  texto.value = criterio.texto;
  // Mismos límites que la API.
  const limitar = () => {
    texto.maxLength = campo.value === 'nombre' ? 250 : 30;
    texto.value = texto.value.slice(0, texto.maxLength);
  };
  limitar();

  let temporizador;

  function aplicar(espera = 0) {
    clearTimeout(temporizador);
    Object.assign(criterio, { campo: campo.value, texto: texto.value.trim(), page: 1 });
    alCambiar();
    if (espera) temporizador = setTimeout(alBuscar, espera);
    else alBuscar();
  }

  texto.addEventListener('input', () => aplicar(ESPERA_MS));
  campo.addEventListener('change', () => { limitar(); aplicar(); });

  return el(
    'form',
    { class: 'buscador', role: 'search', onsubmit: (e) => { e.preventDefault(); aplicar(); } },
    el('label', {}, 'Buscar por', campo),
    el('label', { class: 'crece' }, 'Buscar clientes', texto),
    el('button', { type: 'submit' }, 'Buscar'),
    el('button', { type: 'button', class: 'secundario', onclick: () => { texto.value = ''; aplicar(); } }, 'Limpiar'),
  );
}

export function parametros() {
  const params = new URLSearchParams({ page: criterio.page });
  if (criterio.texto) params.set(criterio.campo, criterio.texto);
  return params;
}
