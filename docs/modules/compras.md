# Módulo: gestión de compras

## Objetivo
Registrar y gestionar compras asociadas a clientes.

## Responsabilidades
Validar y persistir descripción, importe y relación con el cliente; consultar, modificar y eliminar.

## Entradas
Cliente, `descripcion` e `importe`; identificador de compra para consultar, modificar o eliminar. `fecha_compra` la asigna el servidor. Es el momento del registro; no se anotan compras con fecha pasada, salvo en la [importación](importacion.md).

## Salidas
Compra guardada o consultada, o error.

## Reglas de negocio
- Cada compra pertenece a un solo cliente.
- Descripción obligatoria, hasta 255 caracteres.
- Importe obligatorio, no negativo, en EUR, `NUMERIC(10,2)`. [NEEDS CLARIFICATION: D-07.]
- Eliminar el cliente elimina sus compras.
- PROPUESTO: no se puede mover una compra a otro cliente.

## Casos de uso
1. Registrar compra para un cliente existente.
2. Consultar compra.
3. Modificar compra.
4. Eliminar compra.

## Criterios de aceptación
Ver US4 en la spec.

## Errores posibles
No autenticado; datos no válidos; cliente o compra inexistente; fallo de persistencia.

## Dependencias
Login, clientes, PostgreSQL, API e historial.
