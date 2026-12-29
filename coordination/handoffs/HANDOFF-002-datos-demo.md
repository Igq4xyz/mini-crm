# HANDOFF — 002 Datos sintéticos

## Estado
Completada; pendiente de revisión de Codex.

## Resumen
30 clientes y 70 compras ficticios, cargados en la base local activa a petición del usuario.

## Archivos creados
- `database/seeds/demo.sql`
- `database/docs/datos-demo.md` (cargar, repetir y retirar)

## Archivos modificados
- `coordination/tasks/TASK-002-datos-demo.md`

## Distribución
| Caso | Clientes |
| --- | --- |
| Teléfono y email | 22 |
| Solo email | 3 |
| Solo teléfono | 4 |
| Ninguno | 1 |
| Con compras | 25 |
| Sin compras | 5 |

## Decisiones técnicas
- Identificadores fijos desde 900000001 (`OVERRIDING SYSTEM VALUE`, `ON CONFLICT DO NOTHING`): idempotente y sin columnas nuevas.
- Las compras se insertan solo para los clientes creados en la misma ejecución.
- Fechas repartidas en el pasado, asignadas por SQL. La regla "sin compras con fecha pasada" se refiere al uso de la aplicación; este seed es la excepción, para que el orden se vea.

## Operaciones sobre la base activa
| | Clientes | Compras |
| --- | --- | --- |
| Antes | 1 | 1 |
| Después | 31 | 71 |

Copia previa: `backups/antes-demo_2026-12-28_115911.dump` (local, fuera del repositorio). No se borró ni modificó ningún registro.

## Pruebas ejecutadas
| Prueba | Resultado |
| --- | --- |
| Carga en instalación desechable | Correcta: 30 clientes, 70 compras, ninguna futura |
| Segunda carga | Correcta: 0 inserciones, mismos totales |
| Carga en la base activa | Correcta |
| Comando de retirada de `datos-demo.md` | No ejecutado |

## Solicitud al revisor
Codex debe revisar el seed y la documentación.
