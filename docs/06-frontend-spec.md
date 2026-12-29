# Especificación del frontend

## Objetivo

Interfaz web para iniciar sesión y gestionar clientes y compras, servida en el mismo origen que la API.

## Vistas y capacidades

- Acceso (usuario y contraseña) y cierre de sesión.
- Listado de clientes, del más reciente al más antiguo, paginado.
- Búsqueda por nombre o por teléfono.
- Ficha de cliente con su historial de compras paginado.
- Alta, modificación y eliminación de clientes.
- Alta, consulta, modificación y eliminación de compras.
- Importación de clientes y compras desde archivo, en `#/importar` (enlace «Importar»): plantillas, «Comprobar archivo», «Importar N filas», códigos, detalle de filas e informe CSV; el comportamiento exacto está en [specs/002-importacion-excel/spec.md](../specs/002-importacion-excel/spec.md).

Cinco elementos por página, sin opciones de orden ni tamaño.

## Responsabilidades

HTML estructura, CSS presenta y JavaScript gestiona interacciones y llamadas a la API. El frontend no accede a PostgreSQL ni sustituye la validación del backend. PROPUESTO: no guardar la contraseña ni el token en `localStorage`, e insertar los datos como texto, nunca como HTML.

## Estados de interacción

Carga, resultados, sin resultados, éxito, error de validación, error de API y sesión caducada (PROPUESTO: volver a la vista de acceso).

## Comportamiento propuesto

- Importes mostrados en EUR (D-07).
- Fechas en `Europe/Madrid` (D-20), sin campo para introducirlas.
- Confirmación antes de eliminar; al borrar un cliente, indicar que también se borran sus compras (D-14).

## Criterios de aceptación

- Sin sesión solo se ve la vista de acceso.
- El usuario puede llegar al listado, buscar y abrir una ficha.
- La búsqueda se actualiza al escribir (espera de 250 ms), vuelve a la primera página y descarta respuestas atrasadas.
- La ficha permite gestionar el cliente y sus compras.
- La interfaz comunica el resultado o el error de cada operación.

Contrato: [05-api-spec.md](05-api-spec.md).

## Decisiones pendientes

- [NEEDS CLARIFICATION: D-05 página fuera de rango.]
- [NEEDS CLARIFICATION: D-13 navegadores y tamaños de pantalla.]
- [NEEDS CLARIFICATION: D-17 accesibilidad y teclado.]
- [NEEDS CLARIFICATION: diseño visual y textos.]
- [NEEDS CLARIFICATION: comportamiento ante pérdida de conexión.]
