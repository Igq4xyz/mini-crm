---
description: "Tareas para importar clientes y compras"
---

# Tasks: Importación de clientes y compras

**Input**: [spec.md](spec.md) y [plan.md](plan.md)

**Estado**: completadas el 2026-12-28; pendiente de revisión de Codex.

## Phase 1: Discovery y contrato

- [x] T001 Confirmar estructura de archivos/hojas, reglas de encabezado y catálogo de alias.
- [x] T002 Confirmar formato de fecha/importe, límites y tratamiento de filas inválidas.
- [x] T003 Confirmar matching, duplicados, campos vacíos, fechas de compra y resultado/log.
- [x] T004 Diseñar contrato API de upload y catálogo de códigos de respuesta.

## Phase 2: Parser y validación

- [x] T005 Seleccionar y justificar parser; documentar dependencias antes de instalarlas.
- [x] T006 Validar extensión, contenido, tamaño y estructura.
- [x] T007 Normalizar cabeceras y aplicar alias sin colisiones silenciosas.

## Phase 3: Importación

- [x] T008 Procesar y validar filas de clientes; crear o actualizar.
- [x] T009 Asociar compras a clientes inequívocos y persistir las filas válidas.
- [x] T010 Resumen y errores codificados por fila, sin valores personales en logs.

## Phase 4: Interfaz y validación

- [x] T011 Selección y envío del archivo, comprobación, confirmación, resultado e informe.
- [x] T012 Probar autenticación, formatos, alias, errores, matching, duplicados, límites y ausencia de PII.
- [x] T013 Documentación de uso y handoff.

## No verificado

- [ ] Prueba con un archivo real del usuario (no facilitado) y con archivos guardados por Microsoft Excel o LibreOffice.
