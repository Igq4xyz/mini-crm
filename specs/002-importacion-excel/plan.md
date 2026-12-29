# Implementation Plan: Importación de clientes y compras

**Feature**: `002-importacion-excel` | **Spec**: [spec.md](spec.md)

## Estado

Plan aprobado por el usuario e implementado el 2026-12-28, incluidas las dependencias y la actualización de la aplicación en marcha.

## Diseño

```text
POST /api/importaciones/{tipo}
  api/importaciones.py      HTTP: sesión, archivo, confirmar
  use_cases/importacion.py  proceso por filas, coincidencias, resultado y log
  lectores/tabular.py       .xlsx / .xls / .csv → filas; límites y contenido
  domain/importacion.py     alias, conversión y validación de celdas
  repositories/importacion.py  consultas propias (reutiliza clientes/compras)
frontend/js/importacion.js  comprobar → confirmar → informe
```

- La comprobación ejecuta el proceso real dentro de un punto de guardado y lo deshace: no hay dos lógicas que puedan divergir.
- Todas las filas se validan antes de escribir; la confirmación es una transacción.
- Un bloqueo (`pg_advisory_xact_lock`) serializa importaciones simultáneas.
- Los clientes se cargan en memoria y se comparan en Python con la misma normalización de teléfono que la búsqueda.
- Sin tablas ni migraciones nuevas.

## Dependencias aprobadas

| Paquete | Versión | Motivo |
| --- | --- | --- |
| `openpyxl` | 3.1.5 | Leer `.xlsx` |
| `xlrd` | 2.0.2 | Leer `.xls` (no lee otros formatos) |
| `python-multipart` | 0.0.37 | Subida de archivos en FastAPI |

`.csv` usa la biblioteca estándar. Para no añadir `defusedxml`, los `.xlsx` con `DOCTYPE` o `ENTITY` se rechazan antes de abrirlos y se limita su tamaño descomprimido. `xlwt` se usó una sola vez en un contenedor desechable para generar `backend/tests/fixtures/*.xls`; no es dependencia del proyecto.

## Infraestructura

Nginx admite 2200 kB solo en `/api/importaciones/`; el resto de la API sigue en 32 kB. El frontend sirve `plantillas/`. Sin cambios en puertos, volúmenes ni Compose.
