# HANDOFF — 004 Importar clientes y compras desde hojas de cálculo

## Estado
Completada (2026-12-28). Pendiente de revisión de Codex.

## Resumen
Importación de clientes y compras desde `.xlsx`, `.xls` y `.csv`: pantalla `#/importar` con plantilla, comprobación sin guardar, confirmación, resultado codificado e informe CSV. Endpoint `POST /api/importaciones/{clientes|compras}`. Desplegada en la aplicación en marcha.

Decisiones confirmadas por el usuario: un archivo por tipo; columnas propuestas con plantillas; conflicto de email/teléfono falla la fila; celdas vacías no borran; fecha del archivo; repetidas se omiten; compra sin cliente falla; comprobar antes de importar; cliente sin contacto se crea salvo mismo nombre; resultado en pantalla y log; 2 MB / 2.000 filas; dependencias, cambio de Nginx y actualización de la app autorizados. Detalle: [spec.md](../../specs/002-importacion-excel/spec.md).

## Archivos creados
- `backend/app/api/importaciones.py`, `use_cases/importacion.py`, `domain/importacion.py`, `repositories/importacion.py`, `lectores/{__init__,tabular}.py`
- `backend/tests/unit/test_importacion_reglas.py`, `tests/contract/test_importacion.py`, `tests/fixtures/{clientes,compras}.xls`
- `frontend/js/importacion.js`, `frontend/plantillas/{clientes,compras}.csv`

## Archivos modificados
- `backend/requirements.txt`, `app/main.py` (ruta y log informativo), `app/api/errors.py` (códigos propios y `ErrorArchivo`)
- `frontend/nginx.conf`, `Dockerfile`, `index.html`, `js/main.js`, `js/api.js` (FormData y código de error), `css/styles.css`, `tests/e2e.py`
- Documentación: `specs/002-importacion-excel/`, `specs/001-mini-crm-mvp/{spec,plan}.md` (excepción de fecha), `docs/` (01, 02, 03, 04, 05, 06, 08, 09, README, modules), TASK-004

## Decisiones técnicas
Ver [plan.md](../../specs/002-importacion-excel/plan.md). Dependencias: `openpyxl==3.1.5`, `xlrd==2.0.2`, `python-multipart==0.0.37`. Sin migraciones.

## Pruebas ejecutadas
- pytest en PostgreSQL desechable (tmpfs): **146 passed**, 1 aviso conocido (StarletteDeprecationWarning). Correcta.
- `frontend/tests/e2e.py` en Chromium, instalación desechable: todos los pasos OK, sin errores de consola, incluida la importación y un archivo de más de 32 kB a través de Nginx. Correcta.
- Registros de esa ejecución: solo códigos y contadores; 0 apariciones de los datos de prueba. Correcta.
- App real: copia `backups/antes-importacion_2026-12-28_123742.dump`, reconstrucción, mismos 31 clientes y 71 compras con idéntica huella MD5 antes y después; `/api/health` OK; importación sin sesión → 401. Correcta.

## Problemas encontrados
Ninguno pendiente.

## Pendiente
- No probado con archivos reales del usuario ni guardados por Microsoft Excel/LibreOffice: los `.xlsx` de prueba los genera openpyxl y los `.xls`, xlwt.
- No se ha probado la restauración de la copia nueva.
- No se ha importado nada en la base real.

## Solicitud al revisor
Codex debe revisar los cambios y en especial: coincidencias (FR-014 a FR-018), tratamiento de archivos no confiables en `lectores/tabular.py` y el riesgo de actualización por teléfono compartido.
