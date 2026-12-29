# Especificación de la API

**Estado:** implementado según las propuestas de este documento (2026-12-28). Las marcas PROPUESTO indican decisiones que se pueden revisar. Además existe `GET /api/health`, sin sesión. Confirmado: API REST sobre HTTP, mismo origen que el frontend (sin CORS), validación en el backend y autenticación obligatoria para los datos.

## Convenciones (PROPUESTAS)

- Prefijo `/api`, cuerpos JSON, sin versionado en el MVP.
- Fechas ISO 8601 con zona. Importes como cadena decimal (`"12.50"`), moneda EUR implícita.
- El cliente no envía `id` ni fechas.
- Listados: `?page=N` (desde 1), 5 por página, respuesta `{ "items": [], "page": 1, "page_size": 5, "total": 0 }`. Confirmado (D-01): no hay parámetros de orden ni tamaño.

## Rutas (PROPUESTAS)

| Método y ruta | Operación | Éxito |
| --- | --- | --- |
| `POST /api/auth/login` | Iniciar sesión (`username`, `password`) | 204 y cookie |
| `POST /api/auth/logout` | Cerrar sesión | 204 |
| `GET /api/auth/session` | Comprobar sesión | 200 |
| `GET /api/clientes` | Listar; `nombre` (prefijo de nombre o apellidos) o `telefono` (exactas y, si no hay, parciales) | 200 |
| `POST /api/clientes` | Crear | 201 |
| `GET /api/clientes/{id}` | Ficha, sin compras embebidas | 200 |
| `PUT /api/clientes/{id}` | Modificar | 200 |
| `DELETE /api/clientes/{id}` | Eliminar con sus compras | 204 |
| `GET /api/clientes/{id}/compras` | Historial paginado | 200 |
| `POST /api/clientes/{id}/compras` | Crear compra | 201 |
| `GET /api/compras/{id}` | Consultar | 200 |
| `PUT /api/compras/{id}` | Modificar descripción e importe | 200 |
| `DELETE /api/compras/{id}` | Eliminar | 204 |

## Importación de clientes y compras

`POST /api/importaciones/{tipo}?confirmar=false` — `tipo` es `clientes` o `compras`. Cuerpo `multipart/form-data` con el campo `archivo`. Requiere sesión. Con `confirmar=false` (por defecto) no guarda nada. Reglas y códigos: [specs/002-importacion-excel/spec.md](../specs/002-importacion-excel/spec.md).

Respuesta 200:

```json
{
  "importacion_id": "3f9a1c2b7d40",
  "tipo": "clientes",
  "confirmado": false,
  "codigo": "IMP-PARCIAL",
  "mensaje": "...",
  "totales": { "filas": 3, "creadas": 1, "actualizadas": 1, "omitidas": 0, "fallidas": 1 },
  "columnas_ignoradas": ["E"],
  "filas": [{ "fila": 4, "accion": "error", "codigo": "FILA-E-VALOR", "campo": "email", "mensaje": "Email no válido" }]
}
```

`filas` no incluye las creadas. Los errores de archivo usan el formato común con `code` `IMP-E-*` (413, 415 o 422).

Solo `login` es accesible sin sesión. Enviar `nombre` y `telefono` a la vez: error de validación.

Las búsquedas van en la URL, así que los registros de acceso no deben guardar la cadena de consulta, que contiene datos personales.

## Errores (PROPUESTOS, D-10)

```json
{ "error": { "code": "validation_error", "message": "...", "fields": { "nombre": "..." } } }
```

| Código | Caso |
| --- | --- |
| 400 | Cuerpo que no es JSON válido |
| 401 | Sin sesión, caducada o credenciales incorrectas |
| 403 | Origen no permitido |
| 404 | Cliente o compra inexistente |
| 422 | Datos no válidos |
| 429 | Demasiados intentos de acceso |
| 500 | Error interno, sin detalles técnicos |

El formato por defecto de FastAPI para 422 es distinto; habrá que adaptarlo.

## Decisiones pendientes

- [NEEDS CLARIFICATION: D-05 total y página fuera de rango.]
- [NEEDS CLARIFICATION: D-08 acentos en la búsqueda.]
- [NEEDS CLARIFICATION: D-09 sesión y límite de intentos.]
- [NEEDS CLARIFICATION: D-10 códigos, mensajes y límites de tamaño.]
