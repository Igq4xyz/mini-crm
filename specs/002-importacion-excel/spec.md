# Feature Specification: Importación de clientes y compras

**Feature Branch**: `002-importacion-excel` (identificador; no existe rama Git en este proyecto)

**Created**: 2026-12-28

**Status**: Decisiones confirmadas por el usuario e implementada (2026-12-28). Pendiente de revisión de Codex.

**Input**: Solicitud del usuario para importar clientes y compras desde Excel/XLSX/CSV, reconocer encabezados variables y mostrar logs con códigos de resultado y error.

> Esta feature amplía el Mini CRM. Modifica una regla de la feature 001 (FR-015): las compras **importadas** pueden conservar su fecha histórica. El alta manual no cambia.

## User Scenarios & Testing

### User Story 1 - Importar clientes (Priority: P1)

El usuario autenticado sube un archivo de clientes, comprueba qué ocurrirá y confirma.

**Acceptance Scenarios**:

1. **Given** un archivo con columnas reconocibles, **When** se comprueba, **Then** se muestran contadores e incidencias y no se guarda nada.
2. **Given** una fila cuyo email o teléfono coincide con un único cliente, **When** se importa, **Then** se actualiza ese cliente; las celdas vacías no borran datos.
3. **Given** una fila sin coincidencia, **When** se importa, **Then** se crea un cliente.
4. **Given** una fila sin email ni teléfono y un cliente con el mismo nombre y apellidos, **When** se importa, **Then** se omite.

### User Story 2 - Importar compras (Priority: P2)

**Acceptance Scenarios**:

1. **Given** una compra con descripción, importe y email o teléfono de un único cliente, **When** se importa, **Then** queda asociada a él.
2. **Given** una fila sin cliente o con coincidencia ambigua, **When** se importa, **Then** falla con su código.
3. **Given** una compra ya registrada, **When** se importa de nuevo, **Then** se omite.
4. **Given** una fecha en el archivo, **When** se importa, **Then** se conserva; sin fecha se usa el momento de la importación.

### User Story 3 - Diagnóstico (Priority: P1)

El usuario ve un código por importación y por cada fila no creada, y puede descargar un informe CSV.

## Functional Requirements

### Archivos

- **FR-001**: Se aceptan `.xlsx`, `.xls` y `.csv`. Un archivo contiene un solo tipo (clientes **o** compras), que se elige en pantalla. En Excel se lee solo la primera hoja.
- **FR-002**: Todas las operaciones requieren sesión.
- **FR-003**: Máximo 2 MB y 2.000 filas de datos.
- **FR-004**: La cabecera es la primera fila no vacía. Las filas vacías se ignoran; el número de fila informado es el de la hoja.
- **FR-005**: El contenido debe corresponder a la extensión. No se ejecutan macros, fórmulas ni enlaces.
- **FR-006**: CSV en UTF-8 (con o sin BOM), UTF-16 con BOM o Windows-1252; separador `;`, `,` o tabulador, detectado en la cabecera.

### Encabezados

- **FR-007**: No distinguen mayúsculas, tildes, espacios repetidos, `_ - . : *` ni `(€)`/`(EUR)`.
- **FR-008**: Solo se reconocen estos alias (no se adivina ningún otro):

| Campo | Encabezados | Clientes | Compras |
| --- | --- | --- | --- |
| nombre | `nombre`, `name` | obligatorio | — |
| apellidos | `apellidos`, `apellido` | obligatorio | — |
| teléfono | `telefono`, `tel`, `telf`, `tlf`, `tfno`, `movil` | opcional | teléfono o email |
| email | `email`, `e mail`, `mail`, `correo`, `correo electronico` | opcional | teléfono o email |
| descripción | `descripcion`, `concepto`, `producto` | — | obligatorio |
| importe | `importe`, `precio`, `total` | — | obligatorio |
| fecha | `fecha`, `fecha compra`, `fecha de compra` | — | opcional |

- **FR-009**: Las columnas no reconocidas se ignoran y se indican por su letra. Dos columnas para el mismo campo rechazan el archivo.

### Valores

- **FR-010**: Se aplican las mismas validaciones que en el alta manual (longitudes, email, teléfono, importe de 0 a 99999999.99).
- **FR-011**: Importe: `1234,56`, `1.234,56` o `1234.56`, con `€` opcional, o celda numérica con dos decimales como máximo. `1,234.56` y `1.234` se rechazan por ambiguos.
- **FR-012**: Fecha: `dd/mm/aaaa`, `dd-mm-aaaa` o `aaaa-mm-dd`, con hora opcional, o celda de fecha. Zona `Europe/Madrid`; sin hora se guarda a las 12:00. No puede ser futura ni anterior a 1900.
- **FR-013**: Las fórmulas fallan la fila (`.xlsx` y `.csv`). En `.xls` solo existe el resultado guardado y se usa como valor.

### Coincidencias y duplicados

- **FR-014**: Email: igualdad sin distinguir mayúsculas. Teléfono: igualdad exacta tras quitar separadores y `+34`. No hay coincidencias parciales.
- **FR-015**: Se reúnen los clientes que coinciden por email **o** por teléfono. Ninguno: no hay coincidencia. Uno: ese. Más de uno: la fila falla (`FILA-E-CONFLICTO`).
- **FR-016**: Al actualizar se cambian nombre y apellidos, y teléfono y email solo si vienen rellenos. Una diferencia solo de formato no cuenta como cambio.
- **FR-017**: Cliente sin email ni teléfono: se crea salvo que exista otro con el mismo nombre y apellidos (sin distinguir mayúsculas).
- **FR-018**: Compra repetida: mismo cliente, descripción (sin distinguir mayúsculas), importe y día. Si la fila no trae fecha, basta cliente, descripción e importe. La regla se aplica también entre filas del mismo archivo.

### Resultado

- **FR-019**: Se guardan las filas válidas y se informa del resto. Un error de archivo no guarda nada.
- **FR-020**: Primero se comprueba (mismo proceso, sin guardar) y después se confirma reenviando el archivo.
- **FR-021**: El resultado se muestra en pantalla y se descarga en CSV. No se guarda historial en la base de datos.
- **FR-022**: Los registros del servidor y el informe incluyen solo identificador de importación, tipo, contadores, número de fila, campo y código; nunca el contenido de las celdas ni el nombre del archivo.
- **FR-023**: La pantalla ofrece plantillas CSV de clientes y compras.

## Códigos

| Resultado | Significado |
| --- | --- |
| `IMP-OK` | Ninguna fila con error (puede haber omitidas) |
| `IMP-PARCIAL` | Hay filas correctas y filas con error |
| `IMP-SIN-FILAS-VALIDAS` | Todas fallan |

| Error de archivo | HTTP | Causa |
| --- | --- | --- |
| `IMP-E-EXTENSION` | 415 | Extensión no admitida |
| `IMP-E-TAMANO` | 413 | Más de 2 MB |
| `IMP-E-ILEGIBLE` | 422 | Dañado, protegido o contenido que no corresponde |
| `IMP-E-VACIO` | 422 | Sin contenido o sin filas de datos |
| `IMP-E-FILAS` | 422 | Más de 2.000 filas |
| `IMP-E-CAMPOS` | 422 | Faltan columnas obligatorias |
| `IMP-E-COLUMNA-DUPLICADA` | 422 | Dos columnas para el mismo campo |

| Fila | Significado |
| --- | --- |
| `FILA-ACTUALIZADA` | Cliente existente actualizado |
| `FILA-O-SIN-CAMBIOS` | El cliente ya estaba igual |
| `FILA-O-MISMO-NOMBRE` | Sin contacto y nombre ya existente |
| `FILA-O-REPETIDA` | Compra ya registrada |
| `FILA-E-OBLIGATORIO` | Falta un valor obligatorio |
| `FILA-E-VALOR` | Valor no válido |
| `FILA-E-FORMULA` | La celda es una fórmula |
| `FILA-E-CONFLICTO` | Email/teléfono de más de un cliente |
| `FILA-E-SIN-CONTACTO` | Compra sin email ni teléfono |
| `FILA-E-SIN-CLIENTE` | Ningún cliente coincide |
| `FILA-E-FECHA-FUTURA` | Fecha posterior a hoy |

## Success Criteria

- **SC-001**: Cada intento produce un código que distingue éxito completo, parcial y errores de archivo.
- **SC-002**: Los alias se reconocen con independencia de mayúsculas y tildes.
- **SC-003**: En una importación mixta se guardan las válidas y no aparecen datos personales en los registros.
- **SC-004**: Ninguna compra se asocia a una coincidencia ambigua.

## Riesgos aceptados y límites

- Una fila que coincide solo por teléfono actualiza a ese cliente aunque el nombre sea otro (teléfonos compartidos o reasignados). La comprobación previa muestra las actualizaciones antes de confirmar.
- Entre comprobar y confirmar los datos pueden cambiar; la confirmación vuelve a evaluar todo.
- No hay opción de deshacer una importación; conviene una [copia](../../database/docs/backup.md) antes de importaciones grandes.
- Dos compras realmente distintas pero idénticas (cliente, descripción, importe y día) se registran una sola vez.
