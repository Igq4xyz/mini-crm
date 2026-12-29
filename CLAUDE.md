# CLAUDE.md — Mini CRM

## 1. Objetivo

Desarrollar un CRM local para gestionar clientes y compras.

Debe funcionar en Windows mediante Docker Compose y permitir el acceso desde otros dispositivos de la misma red local.

## 2. Arquitectura obligatoria

- Frontend: HTML, CSS y JavaScript.
- Backend: Python y FastAPI.
- Base de datos: PostgreSQL.
- Infraestructura: Docker Compose.

Mantener cada componente separado.

El frontend se comunica con el backend mediante API REST.
El backend gestiona la lógica de negocio y el acceso a PostgreSQL.

## 3. Metodología SDD

Seguir Spec-Driven Development.

Antes de implementar:

1. Leer docs/.
2. Leer la especificación del módulo asignado.
3. Revisar el estado actual del proyecto.
4. Identificar dudas.
5. Proponer un plan.
6. Esperar aprobación antes de implementar cuando no exista autorización expresa.

La documentación es la fuente principal de requisitos.

No inventar funcionalidades ni modificar requisitos por iniciativa propia.

## 4. Skills

Consultar las skills disponibles en .claude/skills/.

Priorizar:

- SDD Workflow.
- Architecture Patterns.
- Python Testing Patterns.
- Modern JavaScript Patterns.
- Security Review.
- Code Review Excellent.

Las buenas prácticas de Supabase solo se utilizarán cuando sean compatibles con PostgreSQL local.

## 5. Responsabilidades

Claude Code actúa como desarrollador principal.

Debe:

- Implementar únicamente las tareas asignadas.
- Respetar la arquitectura y las especificaciones.
- Escribir pruebas.
- Documentar cambios importantes.
- Evitar modificaciones fuera del alcance.
- No introducir servicios externos de pago.

## 6. Coordinación

Las tareas se encuentran en coordination/tasks/.

Los informes de revisión de Codex se encuentran en coordination/reviews/.

Los informes de entrega se encuentran en coordination/handoffs/.

Antes de empezar una tarea, leer su archivo de encargo.

Después de implementarla, crear un informe de entrega en coordination/handoffs/.

Si Codex detecta problemas, leer su informe de revisión y corregir únicamente los problemas confirmados y relacionados con la tarea.

No modificar el trabajo de otros agentes sin revisar primero sus cambios.

## 7. Docker y PostgreSQL

- Mantener la persistencia de PostgreSQL.
- No borrar volúmenes.
- No ejecutar migraciones destructivas sin autorización.
- No modificar datos existentes sin permiso.
- No guardar credenciales en el repositorio.

## 8. Pruebas y entrega

Al finalizar:

1. Ejecutar las pruebas pertinentes.
2. Comprobar los cambios.
3. Indicar los archivos modificados.
4. Explicar las decisiones técnicas.
5. Informar de las pruebas ejecutadas y sus resultados.
6. Indicar los problemas pendientes.

Nunca afirmar que una prueba ha pasado si no se ha ejecutado.

## 9. Seguridad

No borrar archivos ni datos sin autorización.

No instalar dependencias, ejecutar migraciones o modificar la infraestructura sin que la tarea lo permita.

Si una instrucción contradice la documentación o la arquitectura, detenerse y consultar.