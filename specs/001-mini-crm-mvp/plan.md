# Implementation Plan: Mini CRM — MVP integrado

**Branch**: `001-mini-crm-mvp` (sin repositorio Git) | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

**Note**: redactado a mano siguiendo `plan-template.md` de GitHub Spec Kit v1.5.1. No hay Spec Kit instalado (no existe `.specify/`) y no se ha ejecutado ningún comando. El usuario ordenó implementar el 2026-12-28.

## Summary

Aplicación web local para que la cuenta `jefe` gestione clientes y compras, con búsqueda e historial. Frontend HTML/CSS/JavaScript y API REST FastAPI bajo un mismo origen HTTP, PostgreSQL como almacenamiento y Docker Compose como ejecución.

## Technical Context

Lo marcado como PROPUESTO necesita aprobación; incluye dependencias que no se pueden instalar sin ella.

**Language/Version**: Python (PROPUESTO 3.13), JavaScript de navegador sin framework, HTML, CSS. [NEEDS CLARIFICATION: D-11]

**Primary Dependencies**: FastAPI (confirmado). PROPUESTO: Uvicorn, SQLAlchemy 2 con psycopg 3, Alembic, y Nginx como servidor del frontend y proxy de `/api`. [NEEDS CLARIFICATION: D-11, D-12]

**Storage**: PostgreSQL con volumen persistente (PROPUESTO versión 17).

**Testing**: PROPUESTO pytest, con PostgreSQL real para integración; frontend con guion de comprobación manual. [NEEDS CLARIFICATION: D-17]

**Target Platform**: Windows con Docker Compose; navegadores de la LAN. [NEEDS CLARIFICATION: D-13 navegadores y red]

**Project Type**: aplicación web (frontend + backend + base de datos).

**Performance Goals**: sin objetivo acordado. [NEEDS CLARIFICATION: D-16]

**Constraints**: HTTP en LAN de confianza, mismo origen, sin servicios externos de pago, sin secretos en el repositorio.

**Scale/Scope**: una cuenta; volumen de clientes y compras sin definir. [NEEDS CLARIFICATION: D-16]

## Constitution Check

No existe `.specify/memory/constitution.md`, así que no hay puerta constitucional de Spec Kit. Como sustituto se comprueban las reglas de `CLAUDE.md` y `AGENTS.md`:

| Regla | Estado en este plan |
| --- | --- |
| Componentes separados, comunicación por API REST | Cumple |
| Spec antes de código | Spec implementada; D-01 a D-04 confirmadas |
| Sin credenciales en el repositorio | Cumple con la propuesta de acceso |
| Sin servicios externos de pago | Cumple |
| Dependencias e infraestructura solo con permiso | Pendiente de aprobación (D-11, D-12) |
| PostgreSQL persistente; sin migraciones destructivas | Cumple en diseño |
| Pruebas para funcionalidad nueva | Incluidas en `tasks.md` |

## Project Structure

### Documentation (this feature)

```text
specs/001-mini-crm-mvp/
├── spec.md
├── plan.md
└── tasks.md
```

No se crean `research.md`, `data-model.md`, `contracts/` ni `quickstart.md`. El modelo de datos está en [04-data-model.md](../../docs/04-data-model.md) y el contrato en [05-api-spec.md](../../docs/05-api-spec.md), para no duplicarlos. Los comandos Spec Kit que esperen esos archivos no los encontrarán.

### Source Code (repository root)

Estructura PROPUESTA; hoy solo existen las carpetas vacías `frontend/`, `backend/`, `database/migrations/`, `database/seeds/` y los README de `*/docs/`.

```text
backend/
├── app/
│   ├── api/            # transporte HTTP
│   ├── use_cases/      # reglas de negocio
│   ├── domain/         # validaciones y normalización, sin framework
│   ├── repositories/   # persistencia
│   └── security/       # hash y sesiones
└── tests/
    ├── unit/
    ├── contract/
    └── integration/
frontend/
├── index.html
├── css/
└── js/
database/
├── migrations/
└── seeds/
docker-compose.yml      # hoy solo comentarios; no es ejecutable
```

**Structure Decision**: separación HTTP → casos de uso → persistencia, con dependencias hacia dentro (skill `architecture-patterns`), sin añadir DDD ni puertos abstractos que el tamaño del MVP no justifica.

## Diseño de acceso y sesión (PROPUESTO)

Confirmado: cuenta `jefe`, contraseña fácil de recordar y fuera del código y del repositorio. Todo lo demás de esta sección es propuesta (D-09).

- **Configuración inicial**: comando de administración ejecutado en el PC anfitrión, que pide la contraseña dos veces sin mostrarla y crea la cuenta. Sin contraseña por defecto, ni en argumentos ni en variables de entorno.
- **Fácil de recordar**: una frase de varias palabras, no reutilizada en otros servicios. Longitud mínima por acordar.
- **Almacenamiento**: solo un hash con sal en PostgreSQL. PROPUESTO `scrypt` de la biblioteca estándar de Python (sin dependencia nueva); alternativa Argon2id (requiere dependencia).
- **Sesión**: token aleatorio; en la base de datos solo su hash. Cookie `HttpOnly`, `SameSite=Strict`, `Path=/`. No puede llevar `Secure` porque el acceso es HTTP.
- **Caducidad**: propuesta de 8 horas de inactividad y 24 horas como máximo.
- **Cierre de sesión**: invalida la sesión en el servidor y borra la cookie.
- **Cambio y recuperación**: repetir el comando en el PC anfitrión; invalida todas las sesiones. Sin recuperación por email.
- **Intentos fallidos**: espera creciente o límite temporal; mensaje genérico.
- **CSRF**: `SameSite=Strict`, cuerpo JSON y comprobación de `Origin` en operaciones que modifican.
- **Secretos de infraestructura**: la contraseña de PostgreSQL en un `.env` local, con un `.env.example` sin valores y `.env` excluido de Git cuando se inicialice.

## Fases, historias y dependencias

| Fase | Contenido | Depende de | Decisiones que la bloquean |
| --- | --- | --- | --- |
| 0 | Cerrar decisiones y aprobar la spec | — | — |
| 1 | Setup | 0 | D-11, D-12 |
| 2 | Base común: configuración, datos, errores | 1 | D-06, D-10 |
| 3 | US1 Login | 2 | D-09 |
| 4 | US2 Clientes | US1 | D-01, D-02, D-05, D-06, D-14 |
| 5 | US3 Búsqueda | US2 | D-03, D-08 |
| 6 | US4 Compras | US2 | D-04, D-07 |
| 7 | US5 Historial | US4 | D-01, D-02, D-05 |
| 8 | Integración, LAN, persistencia, backups | 3–7 | D-13, D-19 |

US3 y US4 son independientes entre sí. El desglose está en [tasks.md](tasks.md).

## Registro de decisiones abiertas

**Actualización 2026-12-28:** al ordenar la implementación sin responder a estas preguntas, se aplicó la propuesta de cada fila. D-01, D-02, D-03, D-04 y D-08 (salvo acentos) se confirmaron después; el resto se puede revisar. Concreciones: contraseña de 12 caracteres como mínimo; 5 intentos fallidos bloquean 60 s; D-19 se quedó en copia manual documentada (sin programación diaria); D-20 Europe/Madrid.

| ID | Pregunta | Propuesta (no confirmada) |
| --- | --- | --- |
| D-01 | ¿Orden y tamaño de página seleccionables por el usuario, o fijos? | **Confirmada 2026-12-28:** fijo, descendente y 5 por página |
| D-02 | ¿Qué fecha define "más reciente"? | **Confirmada 2026-12-28:** clientes por `fecha_creacion`, compras por `fecha_compra`. Desempate por `id`. Editar no reordena |
| D-03 | Normalización y coincidencia del teléfono | **Confirmada en TASK-003:** exactas primero, parciales si no hay. Ver [04-data-model.md](../../docs/04-data-model.md#normalización-del-teléfono-propuesta) |
| D-04 | ¿Qué es la asignación automática de `fecha_compra`? ¿Se pueden registrar compras anteriores? | **Confirmada 2026-12-28:** instante de registro, no editable, sin compras con fecha pasada. Excepción confirmada en la feature 002: compras importadas |
| D-05 | Paginación: mecanismo, total, página fuera de rango | Número de página; devolver total; fuera de rango = lista vacía; la interfaz retrocede |
| D-06 | Validación y limpieza de nombre, email y teléfono; duplicados; `NULL` | Recortar espacios; vacío = `NULL`; email con forma básica `x@y.z`; teléfono con dígitos, espacios, `+ - . ( )`; duplicados permitidos |
| D-07 | Importe: más decimales, coma decimal, representación | Rechazar más de 2 decimales; aceptar coma o punto en la interfaz; cadena decimal en JSON |
| D-08 | Búsqueda por nombre | **Confirmada en TASK-003:** prefijo de `nombre` o de `apellidos`; vacía = listado. Sigue abierto ignorar acentos (hoy se distinguen) |
| D-09 | Configuración de contraseña, hash, sesión, cierre, cambio y recuperación | Sección anterior |
| D-10 | Formato y códigos de error de la API | Ver [05-api-spec.md](../../docs/05-api-spec.md) |
| D-11 | Versiones, ORM, migraciones y dependencias | Ver Technical Context |
| D-12 | ¿Cómo se logra el mismo origen? | Proxy Nginx; alternativa: FastAPI sirve los estáticos (menos piezas, mezcla responsabilidades) |
| D-13 | Red: puerto, IP o nombre del anfitrión, firewall, navegadores | Puerto 8080; reserva DHCP; regla de firewall solo en perfil privado; no publicar PostgreSQL |
| D-14 | Confirmación al eliminar | Confirmar siempre; en clientes, avisar de cuántas compras se borrarán |
| D-15 | Ediciones simultáneas | La última escritura prevalece |
| D-16 | Volumen esperado y objetivos de rendimiento | Sin propuesta: dato del usuario |
| D-17 | Herramientas de prueba, cobertura, accesibilidad, CI | pytest; sin CI; comprobación manual del frontend |
| D-18 | ¿Las notas de `sdd-workflow/a.md` forman parte del producto? | Fuera del MVP |
| D-19 | Backups: frecuencia, destino, retención y prueba de restauración | `pg_dump` diario fuera del volumen, con restauración probada antes de usar datos reales |
| D-20 | Zona horaria de presentación | Guardar `TIMESTAMPTZ`; mostrar en `Europe/Madrid` |

## Riesgos

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| HTTP sin cifrar (aceptado) | Lectura o alteración de credenciales, cookie y datos en la LAN | Condiciones en [03-architecture.md](../../docs/03-architecture.md#seguridad-y-riesgo-aceptado) |
| Contraseña fácil de recordar | Adivinación desde la LAN | Frase de varias palabras y límite de intentos |
| Borrado en cascada sin papelera | Pérdida irreversible | Confirmación (D-14) y backups (D-19) |
| Sin backups definidos | Pérdida total si falla el disco o se borra el volumen | Cerrar D-19 antes de usar datos reales |
| Sin Git | Codex no puede revisar cambios ni se puede revertir | Inicializar Git antes de implementar (requiere permiso) |
| Búsqueda parcial | Un índice B-tree no la acelera | Sin índice especial en el MVP; valorar `pg_trgm` según D-16 |
| Datos personales | Obligaciones legales sin analizar | Que el responsable lo confirme antes de cargar datos reales |

## Criterios de validación

Nada se ha ejecutado. Cada historia se da por validada cuando:

1. Sus escenarios de aceptación tienen una prueba o comprobación manual con resultado registrado.
2. Las pruebas de integración corren contra PostgreSQL, en una base separada de los datos reales.
3. Codex ha revisado el handoff según [coordination/README.md](../../coordination/README.md).
4. El usuario aprueba el resultado.

El MVP exige además SC-001 a SC-006.

## Complexity Tracking

No hay constitución ni violaciones que justificar.
