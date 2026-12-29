# REVIEW — 004 Importación de Excel

## Alcance

Revisé `coordination/tasks/TASK-004-importacion-excel.md`, `coordination/handoffs/HANDOFF-004-importacion-excel.md`, la especificación y el plan de `specs/002-importacion-excel/`, el lector tabular, las reglas de dominio, el caso de uso, el repositorio, el endpoint, la interfaz y las pruebas de backend/E2E declaradas.

No abrí ni modifiqué la base persistente de la aplicación. La ejecución de backend utilizó únicamente `docker-compose.test.yml`, con PostgreSQL efímero en `tmpfs`.

## Resultado

**Requiere una corrección menor antes de cerrar la revisión.** La suite backend pasó completa. La lectura de archivos, los límites principales, autorización y transacción de vista previa están cubiertos razonablemente. Encontré un defecto de consistencia del índice de nombres al actualizar y volver a procesar un nombre dentro del mismo archivo. El E2E no se volvió a ejecutar porque `frontend/tests/run.sh` instala Playwright y Chromium.

## Hallazgos

### Importante

- **El índice de nombres conserva nombres anteriores tras una actualización.** En `backend/app/use_cases/importacion.py`, `_Indice.anotar()` agrega el nombre actual a `self.nombres`, pero nunca retira el nombre anterior. Si una fila actualiza por email/teléfono el nombre de un cliente y una fila posterior del mismo archivo trae el nombre anterior sin contacto, esa segunda fila se omite como `FILA-O-MISMO-NOMBRE`, aunque el nombre anterior ya no corresponda a ningún cliente actual. Retirar el nombre anterior al actualizar, teniendo en cuenta otros clientes que puedan compartirlo, y añadir una regresión para ese orden de filas.

### Menor

- **El CSV descargable no incluye el código de resultado cuando no hay filas de detalle.** `frontend/js/importacion.js` genera una fila vacía cuando `resultado.filas` está vacío. En una importación correcta con todas las filas creadas, el archivo descargado solo contiene encabezados y no incluye `IMP-OK` ni el total. La pantalla sí muestra el resultado. Se recomienda incluir una fila resumen codificada aunque no haya errores/omisiones.
- **No se verificó de forma independiente el navegador.** El handoff reporta un E2E exitoso, pero el runner instala dependencias (`frontend/tests/run.sh`). No lo ejecuté en esta revisión.

## Seguridad y base de datos

- El endpoint de importación requiere sesión. Las pruebas cubren ausencia de sesión y rechazo de origen ajeno.
- El tamaño se limita a 2 MiB en lector y se lee como máximo un byte adicional; la interfaz y Nginx aplican límites correspondientes para la ruta de importación.
- XLSX se valida como ZIP, limita entradas y expansión declarada, exige `xl/workbook.xml` y rechaza DTD/ENTITY. XLS y CSV también verifican estructura/extensión y errores de parseo. Las fórmulas XLSX/CSV se rechazan; XLS solo entrega el valor almacenado, comportamiento documentado.
- Las consultas de persistencia usan SQLAlchemy. La vista previa se ejecuta en savepoint y revierte; la confirmación guarda en una transacción. No hay migración para la funcionalidad.
- Los logs inspeccionados usan identificador aleatorio, tipo, código, contadores y fila/campo/código, sin nombre de archivo ni valores de celdas.
- No se detectó una ruta obvia de SQL injection en los componentes revisados. La inspección estática no sustituye un escaneo especializado de dependencias ni un pentest.
- El locking de importación es global por transacción (`pg_advisory_xact_lock`), lo que serializa importaciones concurrentes. Esto prioriza consistencia y puede limitar concurrencia; no es un fallo funcional para el alcance local.

## Pruebas ejecutadas

- `docker compose -p minicrm-test -f docker-compose.test.yml run --rm --build tests` — **146 passed**, 1 aviso `StarletteDeprecationWarning`, 11.18 s. La base fue la del servicio de pruebas efímero, no la base persistente.
- La suite incluye formatos CSV/XLS/XLSX, alias, importes/fechas, límites de tamaño/filas, archivos dañados, fórmulas, vista previa sin persistencia, confirmación, matching/deduplicación, logs sin PII, autenticación y origen.
- No ejecuté E2E del navegador, Bandit, auditoría de dependencias ni pruebas contra la instancia persistente. El E2E requiere instalar Playwright/Chromium con el runner actual.

## Pendiente para cierre

1. Corregir la actualización del índice de nombres y añadir una regresión.
2. Mejorar el CSV de informe para incluir resumen/código aun cuando todas las filas sean creadas.
3. Ejecutar E2E en un entorno ya preparado con Playwright/Chromium, usando exclusivamente la configuración aislada.

## Veredicto

La importación está funcionalmente bien cubierta en backend y el esquema de base de datos no cambia. **No recomiendo marcar TASK-004 como revisada y cerrada hasta resolver el hallazgo del índice de nombres.** El CSV vacío de detalle es de severidad menor. La cobertura de navegador queda sin verificación independiente en esta pasada.
