// Acceso y cierre de sesión.

import { api } from './api.js';
import { el, formulario } from './ui.js';

export function vistaAcceso(alEntrar) {
  return el(
    'section',
    { class: 'acceso' },
    el('h1', {}, 'Mini CRM'),
    formulario({
      textoBoton: 'Entrar',
      campos: [
        { nombre: 'username', etiqueta: 'Usuario', autocomplete: 'username', autofocus: true },
        { nombre: 'password', etiqueta: 'Contraseña', type: 'password', autocomplete: 'current-password' },
      ],
      enviar: async (datos) => {
        await api('/auth/login', { method: 'POST', body: datos });
        alEntrar();
      },
    }),
  );
}

export const salir = () => api('/auth/logout', { method: 'POST' });
