// Importación de archivos: primero se comprueba (no guarda nada) y después se confirma.

import { api } from './api.js';
import { el } from './ui.js';

const MAX_BYTES = 2 * 1024 * 1024;
const ACCIONES = { actualizar: 'Actualizar', omitir: 'Omitida', error: 'Error' };
const COLUMNAS = {
  clientes: 'Obligatorias: Nombre y Apellidos. Opcionales: Telefono y Email.',
  compras: 'Obligatorias: Descripcion, Importe y Email o Telefono del cliente. Opcional: Fecha (dd/mm/aaaa).',
};

function informeCsv(resultado) {
  const lineas = [
    'importacion;codigo;fila;accion;codigo_fila;campo;mensaje',
    ...(resultado.filas.length ? resultado.filas : [{}]).map((f) => [
      resultado.importacion_id, resultado.codigo, f.fila, f.accion, f.codigo, f.campo, f.mensaje,
    ].map((v) => `"${String(v ?? '').replaceAll('"', '""')}"`).join(';')),
  ];
  return new Blob(['\ufeff', lineas.join('\r\n')], { type: 'text/csv' });
}

function vistaResultado(resultado, confirmar) {
  const { totales, filas, confirmado } = resultado;
  const guardables = totales.creadas + totales.actualizadas;
  const enlace = el('a', { class: 'boton secundario', download: `importacion-${resultado.importacion_id}.csv`, href: '#' },
    'Descargar informe');
  enlace.addEventListener('click', () => {
    URL.revokeObjectURL(enlace.href.startsWith('blob:') ? enlace.href : '');
    enlace.href = URL.createObjectURL(informeCsv(resultado));
  });

  return el('section', { class: 'resultado', 'aria-label': 'Resultado' },
    el('h2', {}, confirmado ? 'Importación terminada' : 'Comprobación (todavía no se ha guardado nada)'),
    el('p', { role: 'status' }, el('strong', {}, resultado.codigo), ` · ${resultado.mensaje}`),
    el('dl', {},
      el('dt', {}, 'Filas leídas'), el('dd', {}, String(totales.filas)),
      el('dt', {}, confirmado ? 'Creadas' : 'Se crearán'), el('dd', {}, String(totales.creadas)),
      el('dt', {}, confirmado ? 'Actualizadas' : 'Se actualizarán'), el('dd', {}, String(totales.actualizadas)),
      el('dt', {}, 'Omitidas'), el('dd', {}, String(totales.omitidas)),
      el('dt', {}, 'Con error'), el('dd', {}, String(totales.fallidas)),
    ),
    resultado.columnas_ignoradas.length > 0
      && el('p', { class: 'detalle' }, `Columnas no reconocidas e ignoradas: ${resultado.columnas_ignoradas.join(', ')}.`),
    el('div', { class: 'acciones' },
      !confirmado && guardables > 0 && el('button', { type: 'button', onclick: confirmar }, `Importar ${guardables} filas`),
      enlace,
    ),
    filas.length > 0 && el('ul', { class: 'lista' }, ...filas.map((f) => el('li', {},
      el('strong', { class: f.accion === 'error' ? 'error' : null }, `Fila ${f.fila} · ${ACCIONES[f.accion]} · ${f.codigo}`),
      el('div', { class: 'detalle' }, f.campo ? `${f.campo}: ${f.mensaje}` : f.mensaje),
    ))),
  );
}

export function vistaImportar() {
  const tipo = el('select', { name: 'tipo' },
    el('option', { value: 'clientes' }, 'Clientes'),
    el('option', { value: 'compras' }, 'Compras'));
  const archivo = el('input', { type: 'file', name: 'archivo', accept: '.xlsx,.xls,.csv' });
  const boton = el('button', { type: 'submit' }, 'Comprobar archivo');
  const ayuda = el('p', { class: 'detalle' });
  const plantilla = el('a', { download: true }, 'Descargar plantilla');
  const salida = el('div', { 'aria-live': 'polite' });

  const alCambiarTipo = () => {
    ayuda.textContent = COLUMNAS[tipo.value];
    plantilla.href = `/plantillas/${tipo.value}.csv`;
  };
  const ocupado = (valor) => {
    for (const control of [tipo, archivo, boton]) control.disabled = valor;
  };

  async function enviar(confirmar) {
    const fichero = archivo.files[0];
    const clase = tipo.value;
    if (!fichero) {
      salida.replaceChildren(el('p', { class: 'error', role: 'alert' }, 'Elige un archivo.'));
      return;
    }
    if (fichero.size > MAX_BYTES) {
      salida.replaceChildren(el('p', { class: 'error', role: 'alert' }, 'IMP-E-TAMANO · El archivo supera el máximo de 2 MB.'));
      return;
    }
    const datos = new FormData();
    datos.append('archivo', fichero);
    ocupado(true);
    salida.replaceChildren(el('p', {}, confirmar ? 'Importando…' : 'Comprobando…'));
    try {
      const resultado = await api(`/importaciones/${clase}?confirmar=${confirmar}`, { method: 'POST', body: datos });
      salida.replaceChildren(vistaResultado(resultado, () => enviar(true)));
    } catch (error) {
      // Si el archivo cambió en disco tras elegirlo, el navegador no puede enviarlo.
      salida.replaceChildren(el('p', { class: 'error', role: 'alert' },
        error.code ? `${error.code} · ${error.message}` : error.message));
    } finally {
      ocupado(false);
    }
  }

  const limpiar = () => salida.replaceChildren();
  tipo.addEventListener('change', () => { alCambiarTipo(); limpiar(); });
  archivo.addEventListener('change', limpiar);
  alCambiarTipo();

  return el('div', {},
    el('p', {}, el('a', { href: '#/clientes' }, '← Clientes')),
    el('h1', {}, 'Importar datos'),
    el('form', { class: 'panel', onsubmit: (event) => { event.preventDefault(); enviar(false); } },
      el('label', {}, 'Qué quieres importar', tipo),
      ayuda,
      el('p', {}, plantilla, ' (.csv). Importa primero los clientes y después sus compras.'),
      el('label', {}, 'Archivo (.xlsx, .xls o .csv; máximo 2 MB y 2.000 filas)', archivo),
      el('div', { class: 'acciones' }, boton),
    ),
    salida,
  );
}
