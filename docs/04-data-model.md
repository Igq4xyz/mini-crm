# Modelo de datos

## Estado

Diseño; no contiene migraciones. Los tipos de `clientes` y `compras` son requisitos del cliente.

## `clientes`

| Columna | Tipo | Regla confirmada | Pendiente o propuesta |
| --- | --- | --- | --- |
| `id` | `BIGINT` | PK autogenerada | PROPUESTO identity |
| `nombre` | `VARCHAR(100)` | obligatorio | Limpieza (D-06) |
| `apellidos` | `VARCHAR(150)` | obligatorio | Limpieza (D-06) |
| `telefono` | `VARCHAR(30)` | opcional | Se guarda como se introduce (PROPUESTO) |
| `email` | `VARCHAR(255)` | opcional | Validación (D-06) |
| `fecha_creacion` | `TIMESTAMPTZ` | la asigna el servidor | PROPUESTO `NOT NULL` |
| `fecha_actualizacion` | `TIMESTAMPTZ` | la asigna el servidor | PROPUESTO `NOT NULL`, actualizada en cada edición |

## `compras`

| Columna | Tipo | Regla confirmada | Pendiente o propuesta |
| --- | --- | --- | --- |
| `id` | `BIGINT` | PK autogenerada | PROPUESTO identity |
| `cliente_id` | `BIGINT` | FK a `clientes.id` | PROPUESTO `NOT NULL` y no modificable |
| `descripcion` | `VARCHAR(255)` | obligatorio | — |
| `importe` | `NUMERIC(10,2)` | obligatorio, `>= 0`, EUR | Máximo `99999999.99`; decimales (D-07) |
| `fecha_compra` | `TIMESTAMPTZ` | la asigna el servidor | Momento del registro; las compras importadas pueden traer su fecha histórica. No editable |
| `fecha_creacion` | `TIMESTAMPTZ` | la asigna el servidor | PROPUESTO `NOT NULL` |
| `fecha_actualizacion` | `TIMESTAMPTZ` | la asigna el servidor | PROPUESTO `NOT NULL` |

La moneda es siempre EUR; PROPUESTO no crear columna de moneda. PostgreSQL redondea los decimales sobrantes en `NUMERIC(10,2)`, así que cualquier rechazo debe hacerlo el backend.

La importación no añade tablas ni columnas; sus resultados no se guardan en la base de datos.

## Cuenta y sesiones (PROPUESTO, D-09)

- `usuarios`: identificador, nombre de usuario único, hash de contraseña y fechas. Una sola fila, `jefe`.
- `sesiones`: hash del token, usuario, creación y caducidad.

Nunca se guarda la contraseña ni el token en claro.

## Relaciones y eliminación

`clientes (1) ── (N) compras`, con `compras.cliente_id → clientes.id ON DELETE CASCADE` (confirmado). Borrado físico; no se ha pedido papelera ni recuperación.

## Normalización del teléfono (PROPUESTA)

Confirmado: se consulta solo `telefono`, y un número con `+34` y sin él coinciden en ambos sentidos.

Regla (D-03, confirmada en TASK-003), aplicada igual al valor guardado y al buscado, sin modificar lo guardado:

1. Quitar espacios, guiones, puntos y paréntesis.
2. Si empieza por `+34`, quitar ese prefijo.
3. Si algún teléfono es igual, mostrar solo los iguales; si no, los que contienen la secuencia. Si el resultado queda vacío, no hay coincidencias.

Límites:

- `0034` no se trata como equivalente a `+34`.
- `34` sin `+` no se considera prefijo.
- Otros prefijos se conservan: solo coinciden si se escriben como parte del número.
- Con pocos dígitos y sin coincidencia exacta se muestran muchos resultados, paginados.

## Orden e índices

- Orden de más reciente a más antiguo. Confirmado (D-02): clientes por `fecha_creacion DESC, id DESC`; compras por `fecha_compra DESC, id DESC`.
- PROPUESTO: índice en `clientes (fecha_creacion DESC, id DESC)` y en `compras (cliente_id, fecha_compra DESC, id DESC)`; este último sirve también para la FK y la cascada.
- La búsqueda parcial sin distinguir mayúsculas no la acelera un B-tree normal, así que se descartan los índices B-tree sobre nombre y teléfono propuestos antes. PROPUESTO no crear índice de búsqueda en el MVP y valorar `pg_trgm` según el volumen (D-16).
- Las consultas van parametrizadas y `%` y `_` del usuario se escapan.

## Decisiones pendientes

- [NEEDS CLARIFICATION: D-06 `NULL`, cadenas vacías, recorte y duplicados.]
- [NEEDS CLARIFICATION: D-07 decimales del importe.]
- [NEEDS CLARIFICATION: D-08 si la búsqueda debe ignorar acentos.]
- [NEEDS CLARIFICATION: D-20 zona horaria de presentación.]

No se introduce ninguna dependencia de Supabase.
