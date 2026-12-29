# REVIEW — 001 MVP integrado

## Tarea revisada

`coordination/tasks/TASK-001-mvp.md` y `coordination/handoffs/HANDOFF-001-mvp.md`. Se inspeccionaron los artefactos SDD, la documentación actual, backend, frontend, migraciones, Docker Compose y pruebas.

## Resultado

**Requiere cambios** antes de dar por cerrada la tarea. La suite backend pasó, pero queda T043 (acceso desde otro dispositivo) y hay un fallo de borde en la configuración de contraseña, además de documentación que no refleja de forma uniforme las decisiones implementadas.

## Resumen

La estructura separa frontend, backend y database. Las consultas usan SQLAlchemy parametrizado; los valores del usuario se insertan en el DOM como texto; el token de sesión no se guarda en `localStorage`; la cookie es `HttpOnly` y `SameSite=Strict`; y los logs de Nginx excluyen la query string. No encontré una ruta obvia de SQL injection o XSS en el código inspeccionado.

El usuario aceptó el transporte HTTP únicamente en una LAN de confianza. Por eso la ausencia del atributo `Secure` en la cookie es un riesgo conocido y documentado, no un defecto inesperado: la contraseña, la cookie y los datos pueden observarse o alterarse en tránsito dentro de esa red.

## Problemas encontrados

### Críticos

- Ninguno identificado durante esta revisión.

### Importantes

- **Longitud de contraseña inconsistente.** El comando local acepta cualquier contraseña de al menos 12 caracteres en [`admin.py`](../../backend/app/security/admin.py#L16), pero el modelo de login rechaza contraseñas de más de 200 caracteres en [`schemas.py`](../../backend/app/api/schemas.py#L20). Configurar una contraseña más larga funciona en el comando, pero luego el API la rechaza antes de verificarla. Igualar los límites y añadir una regresión para el máximo.

- **La validación de LAN sigue pendiente y la checklist está adelantada.** T043 permanece sin marcar en [`tasks.md`](../../specs/001-mini-crm-mvp/tasks.md#L149), y el handoff declara correctamente que no se probó el segundo dispositivo. Aun así, la checklist de aceptación de la tarea marca como completo que la funcionalidad cumple los requisitos en [`TASK-001-mvp.md`](../tasks/TASK-001-mvp.md#L31). Mantener el estado parcial y esa casilla pendiente hasta verificar CA-006 desde otro dispositivo.

- **La spec y los documentos de requisitos no están sincronizados con el comportamiento implementado.** `plan.md` aplica propuestas para D-01/D-02/D-03/D-04 (página fija de cinco, orden por fecha, normalización `+34` y fecha de compra al registrar), y el código las implementa. `spec.md` y `docs/02-requirements.md` aún las marcan como `[NEEDS CLARIFICATION]`; `docs/04-data-model.md` y `docs/05-api-spec.md` también dejan partes de D-03/D-04/D-01 abiertas. Además, sigue sin estar resuelto si “orden y paginación configurables” significa controles seleccionables o solo orden descendente y cinco por página. Confirmar esa interpretación y sincronizar las fuentes antes de considerar la spec cerrada.

- **El procedimiento de restauración de backup puede borrar una base preexistente.** En [`backup.md`](../../database/docs/backup.md#L23), `createdb prueba_restauracion` falla si ese nombre ya existe, pero PowerShell puede continuar con `pg_restore` y llegar a `dropdb prueba_restauracion` ([línea 26](../../database/docs/backup.md#L26)). El resultado puede borrar una base ajena a la prueba. Hacer que el procedimiento falle de forma segura si la base ya existe y limpiar solo una base temporal que la secuencia haya creado. No ejecuté este procedimiento.

### Menores

- La suite reporta un aviso de deprecación: Starlette `TestClient` con la versión instalada de `httpx`; revisar la combinación de dependencias en una actualización futura.
- El handoff describe PostgreSQL “en memoria”; la configuración verificable es un PostgreSQL real en un contenedor con `tmpfs` para sus datos. Recomiendo describirlo como base de pruebas efímera en `tmpfs`.
- El bloqueo de login vive en memoria, permite cinco fallos por IP cada 60 segundos y se reinicia al reiniciar el backend. Está indicado en el handoff. Es defensa limitada y aceptable solo dentro del alcance local declarado; no protege frente a reinicios o múltiples IPs.
- `frontend/tests/run.sh` instala Playwright y Chromium sin fijar versión. Eso hace que el recorrido automatizado no sea totalmente reproducible desde el repositorio.
- La coordinación menciona `coordination/reviews/`, pero la plantilla existente está en `coordination/review/`. Este informe se dejó en `reviews/`, siguiendo `AGENTS.md` y `coordination/README.md`; conviene unificar la ruta.

## Pruebas

- **Backend:** `docker compose -p minicrm-test -f docker-compose.test.yml run --rm --build tests` — **88 pasaron, 1 aviso**, en 8,85 s. La base de pruebas usa `tmpfs`; después se retiraron únicamente el contenedor y la red `minicrm-test`.
- **Configuración Compose:** `docker compose ... config --quiet` para la configuración principal y para la de pruebas — sin errores de configuración. Docker mostró avisos de acceso a `C:\Users\Izan\.docker\config.json`.
- **Frontend E2E:** no se volvió a ejecutar. El runner instala Playwright/Chromium y Python no está ejecutable localmente en este entorno. El resultado previo del handoff queda como afirmación del implementador, no como evidencia independiente de esta revisión.
- **Persistencia de la instalación principal y acceso LAN:** no se probaron en esta revisión para no iniciar ni operar sobre el volumen persistente. El acceso desde otro dispositivo sigue pendiente en T043.
- **Herramientas de seguridad automatizadas:** no se ejecutó Bandit/Ruff ni un auditor de dependencias; no están configurados como parte de esta suite.

## Comprobación de requisitos

- [ ] Cumple todos los criterios de aceptación: CA-006/T043 sigue pendiente.
- [x] Respeta la separación general de arquitectura.
- [ ] No se puede verificar el alcance completo mediante diff: no existe `.git` y `git` no está disponible. Los archivos revisados están dentro de las rutas declaradas en la tarea.
- [ ] No contiene problemas de seguridad conocidos: hay un límite de contraseña inconsistente y el transporte HTTP conserva el riesgo aceptado por el usuario.
- [ ] Las pruebas son suficientes para aprobación final: backend sí; E2E y acceso LAN no se verificaron de forma independiente.

## Cambios solicitados a Claude

1. Alinear el límite máximo de contraseña entre el comando de administración y el endpoint de login, y añadir una prueba para el límite.
2. Dejar T043 y la checklist de aceptación en estado pendiente hasta verificar el acceso desde otro dispositivo.
3. Resolver y reflejar D-01 a D-04 en la spec y documentos relacionados, especialmente la ambigüedad de orden/paginación seleccionables.
4. Proteger la receta de restauración de prueba contra una base `prueba_restauracion` ya existente.
5. Hacer reproducible el E2E fijando la versión de Playwright/Chromium o documentando una imagen/entorno versionado.

## Conclusión

El backend tiene buena cobertura inicial y las 88 pruebas ejecutadas pasan. La revisión de seguridad no encontró una vulnerabilidad directa de SQL injection o XSS en los componentes inspeccionados; sí encontró el desajuste de contraseña y un riesgo de borrado accidental en la guía de backup. Como falta verificar acceso LAN y las decisiones/documents no están completamente sincronizados, la tarea queda **pendiente de cambios y validación**, no aprobada todavía.
