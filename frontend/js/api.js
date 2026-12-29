// Cliente HTTP de la API (mismo origen).

export class ApiError extends Error {
  constructor(status, message, fields = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

export async function api(path, { method = 'GET', body } = {}) {
  // FormData lleva su propio Content-Type; el resto se envía como JSON.
  const archivo = body instanceof FormData;
  let response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: body && !archivo ? { 'Content-Type': 'application/json' } : {},
      body: archivo ? body : body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, 'No hay conexión con el servidor.');
  }
  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const error = data?.error;
    // La sesión ha caducado: main.js vuelve a la pantalla de acceso.
    if (response.status === 401 && path !== '/auth/login') {
      window.dispatchEvent(new CustomEvent('sesion-caducada'));
    }
    const fallo = new ApiError(response.status, error?.message ?? 'El servidor no está disponible.', error?.fields);
    fallo.code = error?.code;
    throw fallo;
  }
  return data;
}
