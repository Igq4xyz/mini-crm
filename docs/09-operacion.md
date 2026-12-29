# Puesta en marcha y uso

Requisito: Windows con Docker Desktop. Los comandos se ejecutan en PowerShell, desde la raíz del proyecto.

## Primera vez

1. Copiar `.env.example` a `.env` y poner en `POSTGRES_PASSWORD` un valor largo y aleatorio. Es la contraseña interna de la base de datos.
2. Arrancar:

   ```powershell
   docker compose up -d --build --wait
   ```

3. Fijar la contraseña de acceso de `jefe` (de 12 a 200 caracteres; conviene una frase de varias palabras no usada en otro sitio):

   ```powershell
   docker compose exec backend python -m app.security.admin
   ```

4. Abrir `http://localhost:8080`.

Las migraciones se aplican solas al arrancar el backend.

## Uso diario

| Acción | Comando |
| --- | --- |
| Arrancar | `docker compose up -d` |
| Parar (conserva los datos) | `docker compose stop` |
| Estado | `docker compose ps` |
| Registros | `docker compose logs --tail 50` |

**No usar `docker compose down -v`**: el parámetro `-v` borra la base de datos.

## Contraseña olvidada o cambio

Repetir el paso 3 en este PC. Cierra todas las sesiones abiertas.

Tras 5 intentos fallidos el acceso se bloquea 60 segundos. Con Docker Desktop todos los dispositivos pueden verse como un mismo origen, así que el bloqueo puede afectar a todos a la vez.

## Acceso desde otros dispositivos

1. Ver la IP del PC con `ipconfig` (adaptador de la red local).
2. Desde el otro dispositivo abrir `http://IP_DEL_PC:8080`.
3. Si no carga, permitir el puerto en el firewall **solo en redes privadas** (PowerShell como administrador):

   ```powershell
   New-NetFirewallRule -DisplayName "Mini CRM" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private -RemoteAddress LocalSubnet
   ```

Conviene reservar la IP del PC en el router para que no cambie. El tráfico no va cifrado: usar solo en una red de confianza, sin redirigir el puerto en el router (ver [03-architecture.md](03-architecture.md#seguridad-y-riesgo-aceptado)).

## Importar datos

Ver [el módulo de importación](modules/importacion.md). Cada importación deja en `docker compose logs backend` una línea con identificador y códigos, sin datos personales.

## Copias de seguridad

Ver [database/docs/backup.md](../database/docs/backup.md).

## Pruebas

```powershell
docker compose -p minicrm-test -f docker-compose.test.yml run --rm --build tests
docker compose -p minicrm-test -f docker-compose.test.yml down
```

Usan una base de datos en memoria, separada de los datos reales.
