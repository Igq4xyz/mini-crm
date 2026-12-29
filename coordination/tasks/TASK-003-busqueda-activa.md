# TASK — 003 Búsqueda activa de clientes

## Estado
Implementada (2026-12-28); pendiente de revisión de Codex

## Responsable
Claude Code

## Revisor
Codex

## Objetivo
Actualizar el buscador de clientes para que filtre mientras se escribe, con semántica distinta para nombre y teléfono.

## Documentación que debe consultar
- `AGENTS.md` y `CLAUDE.md`
- `specs/001-mini-crm-mvp/spec.md`, `plan.md` y `tasks.md`
- `docs/02-requirements.md`, `docs/05-api-spec.md`, `docs/06-frontend-spec.md`
- `docs/modules/busqueda-clientes.md` y `docs/04-data-model.md`
- Skills locales de SDD, frontend, testing y seguridad relevantes para la tarea

## Alcance

### Debe hacer
- Hacer que la búsqueda se actualice al escribir en el campo “Buscar clientes”, sin exigir pulsar Enter o el botón Buscar.
- En búsqueda por nombre, comparar sin distinguir mayúsculas y exigir que el texto escrito sea prefijo del valor de `nombre` o del valor de `apellidos`. Ejemplo: `pere` encuentra `Aitor` con apellidos `Perez Martinez`; no encuentra un registro donde `pere` solo aparezca en mitad del nombre o apellido.
- En búsqueda por teléfono, consultar únicamente `telefono` y encontrar la secuencia de dígitos en el mismo orden, aunque haya otros dígitos antes o después.
- Normalizar separadores y el prefijo `+34` según la regla existente para que números equivalentes con y sin ese prefijo coincidan.
- Si existe una o más coincidencias exactas de teléfono después de normalizar, mostrar únicamente esas coincidencias exactas. Si no hay coincidencia exacta, mostrar las coincidencias parciales.
- Evitar que una respuesta atrasada de una búsqueda anterior reemplace los resultados de la consulta más reciente.
- Reiniciar la paginación al cambiar el criterio o su texto y mantener los resultados visibles coherentes con el valor actual del campo.
- Añadir pruebas de backend y frontend para las reglas y la actualización activa.
- Sincronizar la spec SDD y la documentación del módulo con el comportamiento confirmado antes de cerrar la tarea.

### No debe hacer
- No buscar teléfonos en nombres, apellidos, email ni otros campos.
- No interpretar el texto de búsqueda como HTML ni cambiar la forma segura de insertar datos en la interfaz.
- No introducir búsqueda por email ni otros filtros.
- No añadir dependencias sin autorización.
- No tocar clientes, compras ni datos de la base activa para demostrar el comportamiento.
- No cambiar reglas de acentos o normalización adicionales a `+34` sin consultarlo si el cambio las requiere.

## Criterios de aceptación
- [x] Al escribir o borrar letras del criterio de nombre, los resultados se actualizan sin una acción adicional.
- [x] `pere` encuentra un cliente cuyo `apellidos` empieza por `Perez`, sin distinguir mayúsculas; no encuentra una coincidencia que solo aparezca en medio del campo.
- [x] Al escribir el teléfono progresivamente, aparecen coincidencias parciales que contienen la secuencia en el mismo orden.
- [x] Una coincidencia exacta de teléfono normalizado tiene prioridad y excluye las coincidencias solo parciales.
- [x] Un número guardado con `+34` y su forma sin prefijo se consideran equivalentes para coincidencia exacta.
- [x] La búsqueda telefónica solo examina el teléfono.
- [x] Una respuesta anterior que termine tarde no pisa resultados de una consulta posterior.
- [x] La paginación vuelve a la primera página al cambiar el texto o el tipo de búsqueda.
- [x] Pruebas automatizadas relevantes pasan y la documentación refleja la nueva semántica.

## Casos que Claude debe aclarar antes de implementarlos si resultan necesarios
- Búsqueda por un segundo apellido cuando `apellidos` contiene más de una palabra: la regla confirmada aquí es prefijo del valor completo de `apellidos`.
- Coincidencia de acentos (`garcia` frente a `García`): no se cambia la regla actual sin confirmar esa decisión.
- Si se requiere debounce, mantener la búsqueda interactiva y proteger el orden de respuestas; explicar la elección en la entrega.

## Archivos que puede modificar
- `frontend/js/busqueda.js` y componentes frontend directamente relacionados
- `backend/app/api/clientes.py`, `backend/app/repositories/clientes.py` y lógica de dominio relacionada si es necesaria
- Pruebas relacionadas en `backend/tests/` y `frontend/tests/`
- `specs/001-mini-crm-mvp/spec.md` y documentación de búsqueda/API directamente necesaria para reflejar los requisitos

No modificar migraciones, datos existentes, otras funciones CRUD ni la configuración de infraestructura.

## Restricciones
- No implementar hasta que el usuario apruebe esta tarea.
- No borrar datos ni volúmenes.
- No iniciar contenedores ni ejecutar migraciones.
- No inventar requisitos de búsqueda que no estén en este encargo o en la documentación vigente.
- Si la actualización activa requiere cambiar el contrato API, indicar ese cambio en el plan antes de implementarlo.

## Entrega esperada
Crear `coordination/handoffs/HANDOFF-003-busqueda-activa.md` con archivos cambiados, reglas implementadas, pruebas ejecutadas y decisiones pendientes. Codex revisará el handoff y los cambios reales.
