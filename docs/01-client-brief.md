# Mini CRM — resumen del cliente

## Objetivo

Crear una aplicación local para gestionar clientes y sus compras. Se ejecutará en Windows mediante Docker Compose y deberá poder abrirse desde otros dispositivos de la misma red local.

## Usuarios y capacidades solicitadas

Una cuenta local, con nombre de usuario `jefe`. Podrá registrar, consultar, buscar, modificar y eliminar clientes; consultar fichas; registrar compras asociadas; y consultar, modificar y eliminar compras.

## Componentes solicitados

- Frontend web con HTML, CSS y JavaScript.
- Backend Python con FastAPI, lógica de negocio, validación y API REST.
- PostgreSQL para persistencia y relaciones.
- Docker Compose para ejecución local.

## Alcance explícito

Inicio de sesión, gestión de clientes y compras, búsqueda de clientes por nombre o teléfono, fichas e historial de compras. Importes en EUR. Acceso por HTTP en una LAN de confianza.

## Fuera de alcance o sin definir

Añadido después del MVP: [importación de clientes y compras](modules/importacion.md) desde hojas de cálculo.

No se han pedido roles, multiusuario, exportación, informes, pagos, sincronización externa ni despliegue fuera de la red local. No se asume que estén incluidos. La política de copias de seguridad está sin definir (D-19).

## Decisiones abiertas

- [NEEDS CLARIFICATION: D-13 navegadores y dispositivos admitidos, y alcance de la LAN de confianza.]
- [NEEDS CLARIFICATION: D-18 si albaranes, facturas y extracción de datos (notas en `.claude/skills/sdd-workflow/a.md`) forman parte del producto.]
