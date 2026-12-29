---

description: "Lista de tareas del MVP de Mini CRM"
---

# Tasks: Mini CRM — MVP integrado

**Input**: Design documents from `/specs/001-mini-crm-mvp/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [04-data-model.md](../../docs/04-data-model.md), [05-api-spec.md](../../docs/05-api-spec.md)

**Tests**: incluidas; `CLAUDE.md` y `AGENTS.md` exigen pruebas.

**Organization**: por historia de usuario. Redactado a mano sobre `tasks-template.md` de Spec Kit v1.5.1.

**Estado**: implementado el 2026-12-28; evidencia en `coordination/handoffs/HANDOFF-001-mvp.md`. `[x]` = comprobada por el implementador, sin revisión de Codex todavía. T043: comprobada por el usuario desde otro dispositivo.

Diferencias con las rutas previstas: la normalización y las validaciones se prueban juntas en `backend/tests/unit/test_dominio.py`; el recorrido de la interfaz está en `frontend/tests/e2e.py`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: puede hacerse en paralelo (archivos distintos, sin dependencias pendientes)
- **[Story]**: US1 Login, US2 Clientes, US3 Búsqueda, US4 Compras, US5 Historial

## Phase 1: Setup (Shared Infrastructure)

- [x] T001 Crear la estructura de `backend/app/`, `backend/tests/` y `frontend/` del plan
- [x] T002 Declarar las dependencias aprobadas en `backend/requirements.txt`
- [x] T003 [P] Crear `.env.example` sin valores y `.gitignore` con `.env`
- [x] T004 Definir PostgreSQL con volumen, backend y frontend en `docker-compose.yml`

## Phase 2: Foundational (Blocking Prerequisites)

**⚠️ CRITICAL**: ninguna historia empieza antes de terminar esta fase

- [x] T005 Cargar la configuración desde el entorno en `backend/app/config.py`
- [x] T006 Configurar la conexión y las transacciones en `backend/app/repositories/db.py`
- [x] T007 Crear la migración inicial de `clientes` y `compras` en `database/migrations/`
- [x] T008 [P] Implementar el formato común de errores en `backend/app/api/errors.py`
- [x] T009 [P] Preparar la base de datos de pruebas aislada en `backend/tests/conftest.py`
- [x] T010 [P] Crear el cliente HTTP y el tratamiento de errores en `frontend/js/api.js`
- [x] T011 Probar restricciones, índice y cascada en `backend/tests/integration/test_schema.py`

**Checkpoint**: esquema y base común comprobados

## Phase 3: User Story 1 - Acceso con la cuenta local (Priority: P1) 🎯 MVP

**Goal**: entrar y salir con la cuenta `jefe`; la API queda protegida.

**Independent Test**: configurar la cuenta, entrar, salir y comprobar el rechazo posterior.

### Tests for User Story 1

- [x] T012 [P] [US1] Probar hash, verificación y caducidad en `backend/tests/unit/test_security.py`
- [x] T013 [P] [US1] Probar login, logout, rechazo sin sesión y límite de intentos en `backend/tests/contract/test_auth.py`

### Implementation for User Story 1

- [x] T014 [US1] Crear la migración de cuenta y sesiones en `database/migrations/`
- [x] T015 [US1] Implementar hash y sesiones en `backend/app/security/`
- [x] T016 [US1] Crear el comando de configuración y cambio de contraseña en `backend/app/security/admin.py`
- [x] T017 [US1] Implementar login, logout, sesión y protección de rutas en `backend/app/api/auth.py`
- [x] T018 [US1] Crear la vista de acceso y el cierre de sesión en `frontend/js/auth.js` y `frontend/index.html`

**Checkpoint**: US1 verificable por sí sola

## Phase 4: User Story 2 - Gestión de clientes (Priority: P2)

**Goal**: alta, listado, ficha, edición y borrado.

**Independent Test**: recorrido completo de un cliente.

### Tests for User Story 2

- [x] T019 [P] [US2] Probar validación y limpieza de campos en `backend/tests/unit/test_clientes.py`
- [x] T020 [P] [US2] Probar rutas, orden, paginación y errores en `backend/tests/contract/test_clientes.py`

### Implementation for User Story 2

- [x] T021 [P] [US2] Implementar validaciones en `backend/app/domain/clientes.py`
- [x] T022 [US2] Implementar persistencia en `backend/app/repositories/clientes.py`
- [x] T023 [US2] Implementar casos de uso en `backend/app/use_cases/clientes.py`
- [x] T024 [US2] Implementar rutas en `backend/app/api/clientes.py`
- [x] T025 [US2] Crear listado, ficha, formulario y confirmación de borrado en `frontend/js/clientes.js`

**Checkpoint**: US1 y US2 operativas

## Phase 5: User Story 3 - Búsqueda de clientes (Priority: P3)

**Goal**: localizar por nombre o teléfono.

**Independent Test**: casos con mayúsculas y con o sin `+34`.

### Tests for User Story 3

- [x] T026 [P] [US3] Probar la normalización telefónica en `backend/tests/unit/test_telefono.py`
- [x] T027 [P] [US3] Probar coincidencias, vacíos y caracteres `%` `_` en `backend/tests/integration/test_busqueda.py`

### Implementation for User Story 3

- [x] T028 [P] [US3] Implementar la normalización en `backend/app/domain/telefono.py`
- [x] T029 [US3] Añadir las consultas parametrizadas en `backend/app/repositories/clientes.py`
- [x] T030 [US3] Añadir los filtros de búsqueda en `backend/app/api/clientes.py`
- [x] T031 [US3] Crear el buscador y los resultados en `frontend/js/busqueda.js`

**Checkpoint**: US3 verificable

## Phase 6: User Story 4 - Gestión de compras (Priority: P4)

**Goal**: registrar, consultar, modificar y eliminar compras.

**Independent Test**: recorrido completo de una compra desde una ficha.

### Tests for User Story 4

- [x] T032 [P] [US4] Probar importes límite y fechas en `backend/tests/unit/test_compras.py`
- [x] T033 [P] [US4] Probar rutas, cliente inexistente y errores en `backend/tests/contract/test_compras.py`

### Implementation for User Story 4

- [x] T034 [P] [US4] Implementar validaciones en `backend/app/domain/compras.py`
- [x] T035 [US4] Implementar persistencia en `backend/app/repositories/compras.py`
- [x] T036 [US4] Implementar casos de uso en `backend/app/use_cases/compras.py`
- [x] T037 [US4] Implementar rutas en `backend/app/api/compras.py`
- [x] T038 [US4] Crear alta, detalle, edición y borrado en `frontend/js/compras.js`

**Checkpoint**: US4 verificable

## Phase 7: User Story 5 - Historial de compras (Priority: P5)

**Goal**: ver las compras de un cliente, paginadas.

**Independent Test**: dos clientes con compras; cada historial muestra solo las suyas.

### Tests for User Story 5

- [x] T039 [P] [US5] Probar aislamiento, orden, paginación y cliente inexistente en `backend/tests/integration/test_historial.py`

### Implementation for User Story 5

- [x] T040 [US5] Añadir la consulta del historial en `backend/app/repositories/compras.py`
- [x] T041 [US5] Añadir la ruta del historial en `backend/app/api/compras.py`
- [x] T042 [US5] Mostrar el historial en la ficha en `frontend/js/historial.js`

**Checkpoint**: las cinco historias operativas

## Phase 8: Polish & Cross-Cutting Concerns

- [x] T043 Comprobar acceso desde host y desde otro dispositivo de la LAN y registrar el resultado en `coordination/handoffs/`
- [x] T044 Comprobar persistencia tras recrear contenedores sin borrar volúmenes
- [x] T045 Documentar y probar backup y restauración en `database/docs/backup.md`
- [x] T046 [P] Revisar seguridad (entradas, SQL, DOM, cookies, registros sin datos personales)
- [x] T047 [P] Documentar arranque, configuración y firewall en `docs/`

## Dependencies & Execution Order

- Setup → Foundational → US1 → US2.
- US3 y US4 dependen de US2 y no entre sí; US5 depende de US4.
- Phase 8 depende de todas las historias.
- Dentro de cada historia: pruebas (deben fallar primero) → dominio → persistencia → casos de uso → API → interfaz.
- En paralelo solo las tareas `[P]`. Varios agentes no editan a la vez el mismo archivo.

## Implementation Strategy

Entrega incremental: una tarea de `coordination/tasks/` por fase o historia, con handoff y revisión de Codex antes de la siguiente. La plantilla indica un commit por tarea; hoy no hay repositorio Git.

## Trazabilidad y bloqueos

| Tareas | Requisitos | Bloqueadas por | Comprobación |
| --- | --- | --- | --- |
| T001–T004 | FR-018, FR-020 | D-11, D-12, D-13 | Arranque de la solución |
| T005–T011 | FR-007, FR-013, FR-015 | D-04, D-06, D-10 | Pruebas de esquema |
| T012–T018 | FR-001 a FR-004, FR-019 | D-09 | Escenarios US1, SC-001, SC-006 |
| T019–T025 | FR-005 a FR-008, FR-016, FR-017 | D-01, D-02, D-05, D-06, D-14 | Escenarios US2 |
| T026–T031 | FR-009 a FR-011 | D-03, D-08 | Escenarios US3, SC-003 |
| T032–T038 | FR-012, FR-013, FR-015 | D-04, D-07, D-20 | Escenarios US4 |
| T039–T042 | FR-014, FR-016, FR-017 | D-01, D-02, D-05 | Escenarios US5, SC-004 |
| T043–T047 | FR-018 a FR-020 | D-13, D-19 | SC-002, SC-005 |
