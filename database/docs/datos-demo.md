# Datos ficticios de demostración

[`../seeds/demo.sql`](../seeds/demo.sql): 30 clientes y 70 compras inventados. Correos `@example.com` y teléfonos que empiezan por `000`.

| Caso | Clientes |
| --- | --- |
| Con teléfono y email | 22 |
| Sin teléfono (con email) | 3 |
| Sin email (con teléfono) | 4 |
| Sin ninguno | 1 |
| Con compras | 25 |
| Sin compras | 5 |

## Cargar

Antes, crear una copia de seguridad ([backup.md](backup.md)). Desde la raíz del proyecto:

```powershell
docker compose cp database/seeds/demo.sql db:/tmp/demo.sql
docker compose exec -T db psql -U minicrm -d minicrm -v ON_ERROR_STOP=1 -f /tmp/demo.sql
docker compose exec -T db rm -f /tmp/demo.sql
```

Solo inserta. Los identificadores van desde 900000001, así que no chocan con los reales, y repetirlo no duplica nada. Si se borra un cliente de demostración, una nueva carga lo recrea con sus compras; una compra suelta borrada no se recrea.

Las fechas se reparten en los últimos meses para que los listados tengan un orden visible. Por eso los clientes reales nuevos aparecen antes.

## Retirar

**Borra** los clientes de demostración y sus compras, incluidas las que se les hayan añadido después. Hacer antes una copia.

```powershell
docker compose exec -T db psql -U minicrm -d minicrm -c "DELETE FROM clientes WHERE id BETWEEN 900000001 AND 900000030 AND (email IS NULL OR email LIKE '%@example.com')"
```

Un cliente de demostración al que se le haya puesto un email real no se borra.
