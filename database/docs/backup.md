# Copias de seguridad y restauración

Las copias contienen datos personales: guardarlas en un lugar protegido y, preferiblemente, en otro disco. `backups/` está excluida del repositorio. No hay copia automática programada (D-19).

Pegar cada bloque **entero** en PowerShell, desde la raíz del proyecto. Cada uno se detiene si un paso falla.

## Crear una copia

```powershell
& {
  New-Item -ItemType Directory -Force backups | Out-Null
  $copia = "backups/minicrm_$(Get-Date -Format yyyy-MM-dd_HHmmss).dump"
  docker compose exec -T db pg_dump -U minicrm -d minicrm -Fc -f /tmp/copia.dump
  if ($LASTEXITCODE -ne 0) { Write-Error 'No se ha creado la copia.'; return }
  docker compose cp db:/tmp/copia.dump $copia
  if ($LASTEXITCODE -ne 0) { Write-Error 'No se ha podido sacar la copia del contenedor.'; return }
  docker compose exec -T db rm -f /tmp/copia.dump
  "Copia creada: $copia"
}
```

No usar `>` de PowerShell para generar la copia: corrompe el archivo binario.

## Comprobar una copia sin tocar los datos reales

Restaura en una base temporal con nombre único y cuenta las filas. Solo borra esa base, y solo si la ha creado este bloque.

```powershell
& {
  $copia = 'backups/NOMBRE.dump'
  $base = "prueba_restauracion_$(Get-Date -Format yyyyMMddHHmmss)"
  docker compose cp $copia "db:/tmp/$base.dump"
  if ($LASTEXITCODE -ne 0) { Write-Error 'No se ha podido leer la copia.'; return }
  docker compose exec -T db createdb -U minicrm $base
  if ($LASTEXITCODE -ne 0) { Write-Error "No se ha creado $base. No se restaura ni se borra nada."; return }
  try {
    docker compose exec -T db pg_restore -U minicrm -d $base --exit-on-error "/tmp/$base.dump"
    if ($LASTEXITCODE -ne 0) { Write-Error 'La copia NO se puede restaurar.'; return }
    docker compose exec -T db psql -U minicrm -d $base -c "SELECT (SELECT count(*) FROM clientes) AS clientes, (SELECT count(*) FROM compras) AS compras;"
  } finally {
    docker compose exec -T db dropdb -U minicrm $base
    docker compose exec -T db rm -f "/tmp/$base.dump"
  }
}
```

## Recuperar los datos reales

**Sustituye el contenido actual**, así que antes hay que crear una copia de lo que haya.

```powershell
& {
  $copia = 'backups/NOMBRE.dump'
  docker compose cp $copia db:/tmp/restaurar.dump
  if ($LASTEXITCODE -ne 0) { Write-Error 'No se ha podido leer la copia. No se cambia nada.'; return }
  docker compose stop backend
  try {
    docker compose exec -T db pg_restore -U minicrm -d minicrm --clean --if-exists --single-transaction /tmp/restaurar.dump
    if ($LASTEXITCODE -ne 0) { Write-Error 'No se ha restaurado; la base queda como estaba.'; return }
    'Datos restaurados.'
  } finally {
    docker compose exec -T db rm -f /tmp/restaurar.dump
    docker compose start backend
  }
}
```

La copia incluye la cuenta y su contraseña de acceso de ese momento.
