# Documentación Mini CRM

## Estado

Especificación en borrador. Lo confirmado se describe como tal; lo pendiente se marca `[NEEDS CLARIFICATION: ...]` o `PROPUESTO`. Los identificadores `D-xx` remiten al registro de decisiones de [plan.md](../specs/001-mini-crm-mvp/plan.md#registro-de-decisiones-abiertas). El MVP está implementado (2026-12-28), pendiente de revisión de Codex y de aprobación del usuario.

## Documentos globales (contexto del proyecto)

| Archivo | Propósito |
| --- | --- |
| [01-client-brief.md](01-client-brief.md) | Objetivo y alcance de producto. |
| [02-requirements.md](02-requirements.md) | Requisitos confirmados y abiertos. |
| [03-architecture.md](03-architecture.md) | Componentes, límites y seguridad. |
| [04-data-model.md](04-data-model.md) | Entidades, restricciones, índices y normalización. |
| [05-api-spec.md](05-api-spec.md) | Contrato REST propuesto. |
| [06-frontend-spec.md](06-frontend-spec.md) | Comportamiento de la interfaz. |
| [07-implementation-plan.md](07-implementation-plan.md) | Resumen de fases. |
| [08-testing.md](08-testing.md) | Estrategia de validación. |
| [09-operacion.md](09-operacion.md) | Puesta en marcha, contraseña, LAN y pruebas. |
| [modules/](modules/README.md) | Resumen por módulo. |

## Feature SDD

El MVP es una única feature en [`specs/001-mini-crm-mvp/`](../specs/001-mini-crm-mvp/): [spec.md](../specs/001-mini-crm-mvp/spec.md), [plan.md](../specs/001-mini-crm-mvp/plan.md) y [tasks.md](../specs/001-mini-crm-mvp/tasks.md).

La importación de clientes y compras desde hojas de cálculo es una feature aparte en [`specs/002-importacion-excel/`](../specs/002-importacion-excel/spec.md). Está implementada (2026-12-28), pendiente de revisión de Codex. Uso: [modules/importacion.md](modules/importacion.md).

- `spec.md` manda sobre el comportamiento del MVP; `docs/` da contexto global. Si discrepan, hay que detenerse y consultar.
- Referencia documental: plantillas de GitHub Spec Kit v1.5.1. Spec Kit no está instalado, no existe `.specify/` y no se ha ejecutado ningún comando, así que no se declara compatibilidad comprobada con ellos.
- Pendiente: anotar esta referencia en `AGENTS.md`, que no se ha modificado.
