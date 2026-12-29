# Coordinación de agentes — Mini CRM

## Objetivo

Coordinar el trabajo de Claude Code y Codex mediante archivos compartidos.

## Roles

### ChatGPT
Ayuda a definir requisitos, arquitectura, especificaciones y tareas.
El usuario traslada las decisiones y documentos al proyecto.

### Claude Code
Implementa las tareas aprobadas y documenta sus entregas.

### Codex
Revisa las especificaciones y el trabajo implementado por Claude.
Detecta errores, riesgos y problemas de calidad.

### Usuario
Es el responsable del proyecto y aprueba las decisiones importantes.

## Flujo de trabajo

1. Crear una tarea en tasks/.
2. Claude Code lee la tarea y propone un plan.
3. El usuario aprueba el plan.
4. Claude implementa la tarea.
5. Claude crea un informe en handoffs/.
6. Codex revisa el código y el informe.
7. Codex crea un informe en reviews/.
8. Si hay problemas, Claude los corrige.
9. Codex comprueba las correcciones.
10. El usuario aprueba el resultado.

## Reglas

- No trabajar simultáneamente sobre los mismos archivos.
- No comenzar una tarea sin especificación.
- No modificar requisitos sin autorización.
- No borrar ni sobrescribir informes anteriores.
- Utilizar nombres identificables para los archivos.
- Mantener un registro de las decisiones importantes.