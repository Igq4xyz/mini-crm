# HANDOFF — 003 Búsqueda activa de clientes

## Estado
Completada; pendiente de revisión de Codex.

## Resumen
La búsqueda se actualiza al escribir, con reglas distintas para nombre y teléfono. El usuario pidió implementar la tarea y, pese a la restricción "No iniciar contenedores", autorizó después ejecutar pruebas en contenedores desechables y reconstruir la aplicación local.

## Archivos creados
- `coordination/handoffs/HANDOFF-003-busqueda-activa.md`

## Archivos modificados
- `backend/app/repositories/clientes.py`
- `backend/tests/integration/test_busqueda.py`
- `frontend/js/busqueda.js`, `frontend/js/clientes.js`
- `frontend/tests/e2e.py`
- `specs/001-mini-crm-mvp/spec.md` y `plan.md` (D-03, D-08)
- `docs/02-requirements.md`, `04-data-model.md`, `05-api-spec.md`, `06-frontend-spec.md`, `modules/busqueda-clientes.md`
- `coordination/tasks/TASK-003-busqueda-activa.md` (estado y criterios)

## Reglas implementadas
- Nombre: prefijo de `nombre` o de `apellidos`, sin distinguir mayúsculas; los acentos se distinguen.
- Teléfono: solo ese campo, con la normalización existente; exactas si las hay, si no las que contienen la secuencia.
- Cambiar texto o tipo vuelve a la página 1.

## Decisiones técnicas
- Sin cambios en el contrato API (mismos parámetros y respuesta) ni en la base de datos.
- Espera de 250 ms tras la última pulsación. Las respuestas anteriores se invalidan al teclear, no al enviar la siguiente petición.
- La prioridad de exactas usa una consulta `EXISTS` previa; así el total y la paginación corresponden al conjunto mostrado.
- La etiqueta del campo pasa de "Texto" a "Buscar clientes", como lo nombra el encargo.

## Pruebas ejecutadas
| Prueba | Resultado |
| --- | --- |
| `pytest` contra PostgreSQL efímero en `tmpfs` | Correcta: 93 superadas, 1 aviso de obsolescencia ya conocido |
| `frontend/tests/e2e.py` en Chromium, instalación desechable | Correcta: incluye escritura progresiva, vuelta a página 1 y respuesta atrasada |
| Aplicación local reconstruida: sirve el nuevo `busqueda.js` | Correcta |

No se añadieron dependencias ni migraciones; no se tocaron datos. Al reiniciar, el backend ejecuta `alembic upgrade head`, que no tenía cambios pendientes.

## Cambios de comportamiento a tener en cuenta
- Ya no se encuentra un texto en mitad del nombre, un segundo apellido ni "nombre apellido" juntos (lo exige el encargo). Se sustituyeron las pruebas anteriores que lo esperaban.
- En teléfono, escribir `+` o `+3` solo puede mostrar números de otros prefijos hasta completar `+34`.

## Pendiente
- D-08: decidir si la búsqueda debe ignorar acentos.
- Los puntos de `coordination/reviews/REVIEW-001-mvp.md` no forman parte de esta tarea y siguen sin corregir.

## Solicitud al revisor
Codex debe revisar los cambios, comprobar los criterios de aceptación y registrar cualquier problema.
