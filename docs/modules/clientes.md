# Módulo: gestión de clientes

## Objetivo
Gestionar el ciclo de vida de clientes y sus fichas.

## Responsabilidades
Capturar, consultar, modificar y eliminar clientes mediante frontend y API, con persistencia en PostgreSQL. La búsqueda se detalla en `busqueda-clientes.md`.

## Entradas
Nombre y apellidos obligatorios; teléfono y email opcionales; identificador para consulta, modificación y eliminación. Las fechas las asigna el servidor. [NEEDS CLARIFICATION: D-06 formato y limpieza de campos.]

## Salidas
Cliente persistido o consultado, o error. PROPUESTO: la ficha no embebe compras; el historial se pide aparte.

## Reglas de negocio
- Longitudes según `04-data-model.md`.
- Al eliminar un cliente, se eliminan sus compras.
- Listado de más reciente a más antiguo; cinco por página, por fecha de alta.
- [NEEDS CLARIFICATION: D-06 duplicados; D-14 confirmación de borrado.]

## Casos de uso
1. Registrar cliente.
2. Consultar listado o ficha.
3. Modificar cliente.
4. Eliminar cliente.

## Criterios de aceptación
Ver US2 en la spec.

## Errores posibles
No autenticado; entrada no válida; cliente inexistente; fallo de persistencia. [NEEDS CLARIFICATION: D-10.]

## Dependencias
Login, API, tabla `clientes`, compras (cascada) y búsqueda.
