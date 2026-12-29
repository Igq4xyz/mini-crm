# Módulo: importación de clientes y compras

## Objetivo

Importar clientes y compras desde hojas de cálculo y saber qué se procesó y qué falló.

## Uso

1. **Importar** (arriba a la derecha) → elegir *Clientes* o *Compras*. Primero los clientes.
2. Opcional: **Descargar plantilla**, rellenarla y guardarla como `.csv` o `.xlsx`.
3. Elegir el archivo y **Comprobar archivo**: no se guarda nada.
4. Revisar contadores e incidencias y pulsar **Importar N filas**.
5. **Descargar informe** si hace falta corregir filas. Subir de nuevo no duplica lo ya importado.

Antes de una importación grande conviene una [copia de seguridad](../../database/docs/backup.md): no hay opción de deshacer.

## Columnas

| Archivo | Obligatorias | Opcionales |
| --- | --- | --- |
| Clientes | Nombre, Apellidos | Telefono, Email |
| Compras | Descripcion, Importe, y Email o Telefono del cliente | Fecha (`dd/mm/aaaa`) |

Formatos `.xlsx`, `.xls`, `.csv`; máximo 2 MB y 2.000 filas; en Excel solo la primera hoja.

## Reglas principales

- Coincidencia por email o teléfono: actualiza el cliente; las celdas vacías no borran.
- Si email y teléfono apuntan a más de un cliente, la fila falla.
- La compra conserva la fecha del archivo; sin fecha, la de la importación.
- Las compras repetidas se omiten.

Alias, formatos, códigos y límites: [specs/002-importacion-excel/spec.md](../../specs/002-importacion-excel/spec.md). Contrato: [05-api-spec.md](../05-api-spec.md#importación-de-clientes-y-compras).
