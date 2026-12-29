# AGENTS.md — Mini CRM

## 1. Objetivo del proyecto

Desarrollar un pequeño CRM local para gestionar clientes y sus compras.

El proyecto debe funcionar en un ordenador con Windows y permitir el acceso desde otros dispositivos de la misma red local.

## 2. Arquitectura

- Frontend: HTML, CSS y JavaScript.
- Backend: Python con FastAPI.
- Base de datos: PostgreSQL.
- Infraestructura: Docker Compose.
- Los servicios deben estar separados y comunicarse mediante una API REST.

No mezclar responsabilidades entre frontend, backend y base de datos.

## 3. Metodología

Seguir siempre Spec-Driven Development (SDD).

Antes de implementar cualquier funcionalidad:

1. Leer los requisitos correspondientes.
2. Leer la especificación del módulo.
3. Revisar la arquitectura existente.
4. Identificar dudas o contradicciones.
5. Proponer un plan de implementación.
6. Esperar aprobación humana cuando la tarea lo requiera.

No inventar requisitos.

## 4. Uso de skills

Consultar y utilizar las skills disponibles en .agents/skills/.

Priorizar las skills relacionadas con:

- SDD Workflow.
- Architecture Patterns.
- Python Testing Patterns.
- Security Review.
- Code Review.

Las skills de Supabase solo deben utilizarse para buenas prácticas compatibles con PostgreSQL local. No introducir dependencias de Supabase.

## 5. Reglas de desarrollo

- No modificar archivos fuera del alcance de la tarea.
- No sobrescribir archivos importantes sin autorización.
- No añadir dependencias sin justificarlo.
- No introducir servicios externos de pago.
- No incluir contraseñas, tokens ni secretos en el código.
- Mantener el código sencillo, legible y mantenible.
- Escribir pruebas para las funcionalidades nuevas.
- Actualizar la documentación cuando cambie el comportamiento.

## 6. Docker y base de datos

- PostgreSQL debe utilizar un volumen persistente.
- No borrar volúmenes ni datos existentes sin autorización.
- No ejecutar migraciones destructivas sin aprobación.
- No cambiar puertos o configuración de servicios sin justificarlo.

## 7. Colaboración con Claude Code

Claude Code puede implementar las tareas asignadas.

Codex debe actuar principalmente como revisor independiente.

Cuando revise el trabajo de Claude:

1. Leer la tarea original.
2. Leer el informe de entrega de Claude.
3. Inspeccionar los cambios reales.
4. Ejecutar o comprobar las pruebas cuando sea posible.
5. Registrar los resultados en coordination/reviews/.

No dar por válido un cambio solo porque Claude diga que funciona.

## 8. Comunicación

Al terminar una tarea, informar de:

- Qué se ha realizado.
- Qué archivos se han creado o modificado.
- Qué decisiones se han tomado.
- Qué pruebas se han ejecutado.
- Resultado de las pruebas.
- Problemas encontrados.
- Qué queda pendiente.

No afirmar que una prueba ha pasado si no se ha ejecutado.

## 9. Seguridad de ejecución

Durante las fases iniciales de análisis y documentación:

- No implementar funcionalidades.
- No instalar dependencias.
- No iniciar contenedores.
- No ejecutar migraciones.
- No borrar archivos.

Solicitar aprobación antes de realizar acciones que puedan modificar datos o el entorno.