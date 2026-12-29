# Plan de implementación (resumen)

Las fases 1 a 7 están implementadas; de la 8 falta comprobar el acceso desde un segundo dispositivo. El plan detallado está en [plan.md](../specs/001-mini-crm-mvp/plan.md) y las tareas en [tasks.md](../specs/001-mini-crm-mvp/tasks.md).

## Fases

0. Cerrar decisiones y aprobar la spec.
1. Setup.
2. Base común: configuración, esquema y errores.
3. US1 Login.
4. US2 Clientes.
5. US3 Búsqueda.
6. US4 Compras.
7. US5 Historial.
8. Integración, LAN, persistencia, backups y documentación.

## Dependencias

Login → Clientes → Búsqueda y Compras (independientes entre sí) → Historial (depende de Compras).

## Condiciones previas

- Decisiones que afecten a la fase resueltas.
- Aprobación de dependencias e infraestructura.
- Tarea creada en `coordination/tasks/`.
- PROPUESTO: repositorio Git inicializado, para que Codex pueda revisar los cambios.
