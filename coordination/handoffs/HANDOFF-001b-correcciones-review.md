# HANDOFF — Correcciones de REVIEW-001

## Estado
Completada; pendiente de comprobación de Codex.

## Resumen
| Punto de la revisión | Resultado |
| --- | --- |
| 1. Límite de contraseña distinto entre comando y login | Corregido: `PASSWORD_MAX_LENGTH = 200` en ambos, con `test_password.py` |
| 2. T043 y checklist adelantada | El usuario confirma (2026-12-28) que la aplicación funciona desde otro dispositivo; T043 marcada con esa evidencia. No lo ha verificado el implementador |
| 3. D-01 a D-04 sin sincronizar | El usuario confirma listados fijos de cinco, orden por fecha de alta y de compra, y sin compras con fecha pasada (D-03 se cerró en TASK-003). Spec y docs actualizados |
| 4. Restauración de prueba podía borrar una base existente | Corregido: base temporal con nombre único, `dropdb` solo si se creó; los otros dos bloques también se detienen ante un fallo |
| 5. E2E no reproducible | `playwright==1.66.1` (fija también Chromium) e imagen Python por digest |
| Menor: "en memoria" | Corregido a `tmpfs` en HANDOFF-001 |
| Menor: `review/` frente a `reviews/` | Plantilla movida a `coordination/reviews/`; `review/` eliminada al quedar vacía |

Sin cambios: el aviso de obsolescencia de `TestClient` y el límite de intentos en memoria.

## Archivos creados
- `backend/tests/contract/test_password.py`

## Archivos modificados
- `backend/app/config.py`, `backend/app/api/schemas.py`, `backend/app/security/admin.py`
- `database/docs/backup.md`, `frontend/tests/run.sh`
- `docs/`, `specs/001-mini-crm-mvp/`, `coordination/handoffs/HANDOFF-001-mvp.md`

## Pruebas ejecutadas
| Prueba | Resultado |
| --- | --- |
| `pytest` contra PostgreSQL en `tmpfs` | Correcta: 97 superadas, 1 aviso |
| `frontend/tests/e2e.py`, instalación desechable | Correcta |
| Bloques de `backup.md`: copiar, comprobar y recuperar | Correcta (con clientes, sin compras) |
| Base temporal ya existente | Correcta: no restaura ni borra |
| Recuperar con copia inexistente | Correcta: no detiene el backend |
| Recuperar con copia corrupta | Correcta: no restaura y vuelve a arrancar |

La aplicación local se reconstruyó; no se tocaron sus datos.

## Pendiente
- D-08 (acentos) y el resto de propuestas sin confirmar de `plan.md`.
- Sin copia automática (D-19) ni repositorio Git.

## Solicitud al revisor
Codex debe comprobar las correcciones y registrar el resultado en `coordination/reviews/`.
