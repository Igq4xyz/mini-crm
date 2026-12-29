# HANDOFF — 001 MVP integrado

## Estado
Parcial: implementado y probado en este PC; falta comprobar el acceso desde un segundo dispositivo (T043) y la revisión de Codex.

## Resumen
US1 a US5: acceso con la cuenta `jefe`, clientes, búsqueda, compras e historial. Tres servicios Docker Compose: Nginx (interfaz y proxy, único puerto publicado, 8080), FastAPI y PostgreSQL 17 con volumen `minicrm_pgdata`.

## Archivos creados
- `backend/` (`app/`, `tests/`, `Dockerfile`, requisitos, `alembic.ini`, `pytest.ini`)
- `frontend/` (`index.html`, `css/`, `js/`, `tests/`, `nginx.conf`, `Dockerfile`)
- `database/migrations/`, `database/docs/backup.md`
- `docker-compose.test.yml`, `.env.example`, `.env` (local, con secreto aleatorio), `.gitignore`, `.dockerignore`
- `docs/09-operacion.md`, `coordination/tasks/TASK-001-mvp.md`

## Archivos modificados
`docker-compose.yml`, `docs/`, `specs/001-mini-crm-mvp/`, README de `*/docs/`.

## Decisiones técnicas
- Se aplicaron las propuestas D-01 a D-20 de `plan.md`; ninguna tiene confirmación expresa.
- SQLAlchemy Core con psycopg 3; Alembic con SQL explícito y sin `downgrade` destructivo.
- Contraseña con `scrypt` de la biblioteca estándar; sesiones en base de datos (solo hash del token).
- Límite de intentos en memoria: se reinicia con el backend.
- Dependencias de Python fijadas. Las imágenes base usan etiquetas móviles (`postgres:17`, `python:3.13-slim`, `nginx:stable-alpine`).

## Pruebas ejecutadas
| Prueba | Resultado |
| --- | --- |
| `pytest` (unitarias, contrato, integración) contra PostgreSQL efímero en `tmpfs` | Correcta: 88 superadas, 1 aviso de obsolescencia de `TestClient` con `httpx` |
| Recorrido en Chromium (`frontend/tests/e2e.py`), incluido ancho de 360 px | Correcta, sin errores de consola |
| Comando de contraseña, con entrada por tubería | Correcta |
| Copia y restauración en base nueva y en la activa (instalación desechable, con clientes y sin compras) | Correcta |
| Persistencia tras `docker compose down` y `up` (sin `-v`) | Correcta |
| Respuesta por `localhost` y por la IP de red desde el propio PC | Correcta |
| Registros de Nginx sin términos de búsqueda | Correcta |
| Acceso desde otro dispositivo de la LAN | No ejecutada |
| Comando de contraseña en terminal interactiva | No ejecutada |

## Problemas encontrados
- La política de seguridad de contenido bloqueaba el icono vacío: corregido.
- El buscador limitaba el nombre a 30 caracteres: corregido; el recorrido se repitió después.
- No se siguió "pruebas primero": código y pruebas se escribieron juntos.
- La seguridad la revisó solo quien implementó.

## Pendiente
- T043: segundo dispositivo y, si hace falta, regla de firewall.
- El usuario debe fijar la contraseña real: la instalación no tiene cuenta.
- Sin copia de seguridad automática (D-19).
- Sin repositorio Git: no hay diff para revisar.

## Solicitud al revisor
Codex debe revisar, en especial, `backend/app/security/`, `backend/app/api/`, `frontend/nginx.conf` y los criterios de `spec.md`.

## Actualización 2026-12-28 (tras REVIEW-001)
- T043: el usuario confirma que la aplicación funciona desde otro dispositivo de su red (`http://192.168.1.144:8080`). No lo ha comprobado el implementador.
- D-01, D-02 y D-04 confirmadas por el usuario.
- Correcciones en `HANDOFF-001b-correcciones-review.md`.
