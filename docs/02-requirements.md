# Requisitos

El detalle verificable del MVP está en [spec.md](../specs/001-mini-crm-mvp/spec.md).

## Requisitos funcionales confirmados

- **RF-001 Clientes:** registrar clientes con nombre y apellidos obligatorios, teléfono y email opcionales.
- **RF-002 Consulta:** consultar listado, ficha individual y clientes por nombre o teléfono.
- **RF-003 Compras:** registrar compras vinculadas a un cliente y consultar el historial de ese cliente.
- **RF-004 Edición y eliminación:** modificar y eliminar clientes y compras.
- **RF-005 Relación:** un cliente puede tener muchas compras; cada compra pertenece a un cliente.
- **RF-006 Eliminación en cascada:** al eliminar un cliente, PostgreSQL eliminará sus compras mediante `ON DELETE CASCADE`.
- **RF-007 Importe:** obligatorio, no negativo, en EUR, con precisión `NUMERIC(10,2)`.
- **RF-008 Ejecución:** ejecución local con Docker Compose y acceso desde dispositivos de la misma red local.
- **RF-009 Acceso:** una cuenta local `jefe`. La contraseña debe ser fácil de recordar y no puede estar en el código ni en el repositorio.
- **RF-010 Transporte:** HTTP, frontend y API en el mismo origen, solo en LAN de confianza.
- **RF-011 Fechas:** las asigna automáticamente el servidor. La compra queda con el momento del registro; en el alta manual no se anotan compras con fecha pasada. Excepción: las compras importadas conservan la fecha del archivo (RF-015).
- **RF-012 Búsqueda por nombre:** activa al escribir; prefijo de `nombre` o de `apellidos`, sin distinguir mayúsculas.
- **RF-013 Búsqueda por teléfono:** activa al escribir; solo el campo teléfono; con y sin `+34` coinciden; las coincidencias exactas excluyen a las parciales.
- **RF-014 Listados:** de más reciente a más antiguo. Cinco elementos por página, sin opciones de orden ni tamaño. Clientes por fecha de alta; compras por fecha de compra.
- **RF-015 Importación de clientes y compras:** permitir importar clientes y compras desde `.xlsx`, `.xls` y `.csv`, un tipo por archivo (máximo 2 MB y 2.000 filas), con alias de encabezados, comprobación previa, coincidencia por email o teléfono, sin duplicar compras, resultado con códigos e informe de filas. El detalle está en [specs/002-importacion-excel/spec.md](../specs/002-importacion-excel/spec.md).

## Restricciones técnicas confirmadas

- Frontend: HTML, CSS, JavaScript.
- Backend: Python y FastAPI.
- Base de datos: PostgreSQL.
- Comunicación frontend-backend: API REST.
- Responsabilidades separadas y documentación propia por componente.

## Criterios de aceptación iniciales

- **CA-001:** se puede registrar, listar, buscar, abrir, modificar y eliminar un cliente.
- **CA-002:** se puede registrar, consultar, modificar y eliminar una compra asociada a un cliente.
- **CA-003:** la ficha de un cliente permite consultar sus compras.
- **CA-004:** una compra rechaza un importe negativo.
- **CA-005:** borrar un cliente elimina sus compras asociadas.
- **CA-006:** el sistema se ejecuta con Docker Compose y se accede desde otro dispositivo de la LAN.
- **CA-007:** sin sesión válida no se puede consultar ni modificar ningún dato.
- **CA-008 (feature de importación):** un archivo permitido produce un resultado identificable con códigos, distingue carga completa/parcial, extensión no admitida y campos requeridos no encontrados; las filas válidas se procesan y las fallidas se reportan. La comprobación previa no guarda nada y los registros no contienen datos personales.

## Requisitos abiertos

- [NEEDS CLARIFICATION: D-05 total y página fuera de rango.]
- [NEEDS CLARIFICATION: D-08 si la búsqueda debe ignorar acentos; hoy los distingue.]
- [NEEDS CLARIFICATION: D-20 zona horaria de presentación.]
- [NEEDS CLARIFICATION: D-06, D-07 validación, duplicados e importes.]
- [NEEDS CLARIFICATION: D-09 contraseña, sesión, cambio y recuperación.]
- [NEEDS CLARIFICATION: D-10 errores de la API.]
- [NEEDS CLARIFICATION: D-13, D-14, D-19 red, confirmación de borrado y backups.]
