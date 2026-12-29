# Módulo: historial de compras

## Objetivo
Consultar las compras de un cliente.

## Responsabilidades
Obtener y presentar las compras del cliente solicitado, sin mezclar datos de otros.

## Entradas
Identificador del cliente y número de página. No se han pedido filtros.

## Salidas
Compras de más reciente a más antigua, por fecha de compra, cinco por página. No se han pedido totales. [NEEDS CLARIFICATION: D-05.]

## Reglas de negocio
- El historial solo incluye compras del cliente solicitado.
- Orden por `fecha_compra` descendente con desempate por `id`.

## Casos de uso
1. Consultar el historial desde la ficha.
2. Abrir, modificar o eliminar una compra desde el historial.

## Criterios de aceptación
Ver US5 en la spec.

## Errores posibles
No autenticado; cliente inexistente; identificador no válido; fallo de persistencia o transporte.

## Dependencias
Login, clientes, compras, API y frontend.
