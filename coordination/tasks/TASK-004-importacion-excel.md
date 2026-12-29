# TASK — 004 Importar clientes y compras desde hojas de cálculo

## Estado
Implementada (2026-12-28), pendiente de revisión de Codex. Decisiones cerradas y plan aprobado por el usuario, incluidas dependencias y actualización de la app. Ver [handoff](../handoffs/HANDOFF-004-importacion-excel.md).

## Responsable
Claude Code

## Revisor
Codex

## Objetivo
Implementar la feature SDD `specs/002-importacion-excel/` para importar clientes y compras desde `.xlsx`, `.xls` y `.csv`, reconocer encabezados variables y mostrar logs con códigos de resultado y error.

## Documentación que debe consultar
- `AGENTS.md` y `CLAUDE.md`
- `specs/002-importacion-excel/spec.md`, `plan.md` y `tasks.md`
- `docs/02-requirements.md`, `docs/04-data-model.md`, `docs/05-api-spec.md`, `docs/06-frontend-spec.md`
- `docs/modules/importacion.md`, `docs/modules/clientes.md` y `docs/modules/compras.md`
- Skills locales de SDD, security-review, arquitectura, testing y frontend relevantes

## Decisiones confirmadas
- Admitir `.xlsx`, `.xls` y `.csv`.
- La importación de clientes actualiza el existente si coincide por email o teléfono; si no hay coincidencia, crea cliente.
- La importación de compras asocia mediante email o teléfono coincidente con un cliente existente.
- Se guardan filas válidas y se reportan filas fallidas.
- Los encabezados son case-insensitive para todos los campos; teléfono reconoce como mínimo `Tel`, `Telf` y `Telefono`.
- Debe haber códigos visibles para éxito completo/parcial, extensión no admitida, campos requeridos no encontrados y fallos de fila.

## Alcance

### Debe hacer
- Resolver primero los bloqueos listados en la feature spec: matching inequívoco, duplicados, estructura de hojas, aliases, fechas, formatos y límites.
- Proponer un plan de implementación y esperar aprobación antes de instalar dependencias o escribir código.
- Implementar el parser y el flujo de upload solo después de cerrar decisiones; actualizar la documentación pertinente.
- Validar archivos por extensión y contenido, limitar recursos y no ejecutar macros/fórmulas/enlaces.
- No incluir PII ni contenido de celdas en logs; identificar incidencias con import ID, número de fila, campo y código.
- Añadir y ejecutar pruebas aisladas contra datos de prueba.

### No debe hacer
- No escribir en la base activa ni importar datos reales durante pruebas.
- No borrar ni reemplazar registros existentes.
- No modificar migraciones de forma destructiva.
- No añadir dependencias sin justificar y aprobar.
- No registrar contraseñas ni datos personales de celdas en logs.

## Criterios de aceptación
- [x] La especificación define formatos, estructura de carga, matching, duplicados y fechas.
- [x] Los encabezados reconocen diferencias de mayúsculas y alias acordados.
- [x] Archivo incorrecto, corrupto o sin campos requeridos produce código claro sin guardar filas.
- [x] Las filas válidas se importan y las inválidas se identifican con códigos y número de fila.
- [x] Clientes coincidentes se actualizan de forma inequívoca; nuevos se crean.
- [x] Compras quedan vinculadas al cliente inequívoco correcto.
- [x] Logs/reportes no exponen PII.
- [x] Pruebas pasan y el handoff documenta archivos y resultados.

## Archivos que puede modificar
- `specs/002-importacion-excel/`
- `coordination/tasks/TASK-004-importacion-excel.md` y su handoff
- Código/pruebas de importación y documentación relacionada, una vez aprobado el plan

## Restricciones
- No implementar mientras las decisiones abiertas no estén resueltas y el plan no esté aprobado.
- No iniciar contenedores ni ejecutar migraciones sobre la base principal.
- No tocar funcionalidades ajenas.
- La carpeta `database/seeds/` no es el mecanismo para esta importación interactiva.

## Entrega esperada
Crear `coordination/handoffs/HANDOFF-004-importacion-excel.md` con archivos, dependencias justificadas, resultados codificados, pruebas ejecutadas y decisiones pendientes.
