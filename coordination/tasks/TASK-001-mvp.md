# TASK — 001 MVP integrado

## Estado
Implementada; pendiente de revisión de Codex

## Responsable
Claude Code

## Revisor
Codex

## Objetivo
Implementar el MVP de `specs/001-mini-crm-mvp/` (US1 a US5). Autorizado por el usuario el 2026-12-28 ("empieza con la implementación de todo").

## Documentación que debe consultar
- `specs/001-mini-crm-mvp/` (spec, plan, tasks)
- `docs/`

## Alcance
### Debe hacer
- Backend, frontend, migraciones, Docker Compose y pruebas de las cinco historias.
- Aplicar las propuestas de `plan.md` en las decisiones que siguen sin respuesta expresa.

### No debe hacer
- Funcionalidades fuera de la spec.
- Tocar contenedores o volúmenes ajenos al proyecto.
- Cambiar el firewall o la configuración de Windows.
- Fijar la contraseña real de `jefe`.

## Criterios de aceptación
- [x] La funcionalidad cumple los requisitos.
- [x] El código respeta la arquitectura.
- [x] Se han añadido las pruebas necesarias.
- [x] Las pruebas se han ejecutado.
- [x] La documentación está actualizada.

## Archivos que puede modificar
`backend/`, `frontend/`, `database/`, archivos de Docker y configuración en la raíz, `docs/`, `specs/001-mini-crm-mvp/`, `coordination/`.

## Restricciones
- No borrar datos.
- Sin servicios externos de pago.

## Entrega esperada
`coordination/handoffs/HANDOFF-001-mvp.md`
