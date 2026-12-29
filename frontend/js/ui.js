// Utilidades de interfaz. Los datos se insertan siempre como texto, nunca como HTML.

export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key.startsWith('on')) node.addEventListener(key.slice(2), value);
    else if (value !== false && value != null) node.setAttribute(key, value === true ? '' : value);
  }
  node.append(...children.filter((child) => child !== false && child != null));
  return node;
}

const euros = new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR' });
const fechas = new Intl.DateTimeFormat('es-ES', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Europe/Madrid',
});

export const formatEuros = (value) => euros.format(Number(value));
export const formatFecha = (value) => fechas.format(new Date(value));

let temporizador;

export function avisar(message, fallo = false) {
  const aviso = document.getElementById('aviso');
  aviso.textContent = message;
  aviso.classList.toggle('fallo', fallo);
  aviso.hidden = false;
  clearTimeout(temporizador);
  temporizador = setTimeout(() => { aviso.hidden = true; }, 5000);
}

/** Ejecuta una acción y muestra el error si falla. */
export async function intentar(action) {
  try {
    await action();
  } catch (error) {
    if (error.status !== 401) avisar(error.message, true);
  }
}

/** Formulario con errores por campo y protección contra envíos repetidos. */
export function formulario({ campos, enviar, textoBoton, cancelar }) {
  const inputs = {};
  const errores = {};
  const general = el('p', { class: 'error', role: 'alert' });
  const boton = el('button', { type: 'submit' }, textoBoton);

  const filas = campos.map(({ nombre, etiqueta, valor, ...atributos }) => {
    inputs[nombre] = el('input', { name: nombre, ...atributos });
    inputs[nombre].value = valor ?? '';
    errores[nombre] = el('span', { class: 'error' });
    return el('label', {}, etiqueta, inputs[nombre], errores[nombre]);
  });

  const onsubmit = async (event) => {
    event.preventDefault();
    general.textContent = '';
    for (const nombre of Object.keys(inputs)) {
      errores[nombre].textContent = '';
      inputs[nombre].removeAttribute('aria-invalid');
    }
    boton.disabled = true;
    try {
      await enviar(Object.fromEntries(Object.entries(inputs).map(([n, i]) => [n, i.value])));
    } catch (error) {
      general.textContent = error.message;
      for (const [nombre, mensaje] of Object.entries(error.fields ?? {})) {
        if (!errores[nombre]) continue;
        errores[nombre].textContent = mensaje;
        inputs[nombre].setAttribute('aria-invalid', 'true');
      }
    } finally {
      boton.disabled = false;
    }
  };

  return el(
    'form',
    { class: 'panel', onsubmit, novalidate: true },
    ...filas,
    general,
    el('div', { class: 'acciones' }, boton, cancelar && el('a', { href: cancelar, class: 'boton secundario' }, 'Cancelar')),
  );
}

export function paginador({ page, page_size: size, total }, irA) {
  const paginas = Math.max(1, Math.ceil(total / size));
  if (paginas === 1) return null;
  return el(
    'nav',
    { class: 'acciones', 'aria-label': 'Paginación' },
    el('button', { type: 'button', class: 'secundario', disabled: page <= 1, onclick: () => irA(page - 1) }, 'Anterior'),
    el('span', {}, `Página ${page} de ${paginas}`),
    el('button', { type: 'button', class: 'secundario', disabled: page >= paginas, onclick: () => irA(page + 1) }, 'Siguiente'),
  );
}
