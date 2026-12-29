# TASK — 002 Datos sintéticos de clientes y compras

## Estado
Implementada y cargada en la base local (2026-12-28); pendiente de revisión de Codex

## Responsable
Claude Code

## Revisor
Codex

## Objetivo
Preparar un conjunto de datos ficticios de clientes y compras para que Mini CRM tenga contenido útil para demostración y comprobación manual.

## Decisiones confirmadas por el usuario (2026-12-28)
- 30 clientes (70 compras).
- Cargarlos en la base local activa, con copia de seguridad previa y solo añadiendo registros.
- Cada cliente con sus datos y sus compras.
- **La mayoría** de los clientes debe tener teléfono, email y compras. Debe haber algunos sin compras, sin email o sin teléfono.

**Para futuras cargas o seeds:** mantener esta proporción. Se ha interpretado "la mayoría" como más de la mitad con teléfono y email a la vez.

## Documentación que debe consultar
- `AGENTS.md` y `CLAUDE.md`
- `database/docs/datos-demo.md` y `database/docs/backup.md`
- `docs/04-data-model.md`

## Alcance

### Debe hacer
- Crear únicamente datos sintéticos, sin información real ni credenciales.
- Importes en EUR, no negativos, compatibles con `NUMERIC(10,2)`.
- Mantenerlos separados de los reales y evitar duplicados al repetir la carga.

### No debe hacer
- Borrar, reemplazar ni actualizar clientes o compras existentes.
- Añadir columnas, restricciones, dependencias o migraciones para los datos de ejemplo.
- Usar correos o teléfonos reales.
- Volver a cargar o retirar datos de la base activa sin que el usuario lo pida.

## Criterios de aceptación
- [x] Se confirmó la cantidad y el modo de carga antes de insertar.
- [x] La mayoría tiene teléfono y email; hay casos sin cada dato opcional.
- [x] La mayoría tiene compras y hay clientes sin ninguna.
- [x] Todas las compras pertenecen a un cliente y cumplen las reglas.
- [x] Repetir la carga no duplica datos ni modifica registros ajenos.
- [x] No se borraron ni reemplazaron datos existentes.
- [x] Se documentaron origen ficticio, carga, aislamiento y comprobaciones.

## Archivos que puede modificar
- `database/seeds/` y `database/docs/`

## Entrega
`coordination/handoffs/HANDOFF-002-datos-demo.md`
