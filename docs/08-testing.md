# Estrategia de pruebas

## Principios

- Verificar el comportamiento frente a [spec.md](../specs/001-mini-crm-mvp/spec.md).
- Separar pruebas unitarias, de contrato, de integración y de aceptación.
- No dar una prueba por ejecutada ni aprobada sin evidencia.

## Cobertura prevista (PROPUESTA: pytest, D-17)

- **Unitarias:** validación, importes, normalización telefónica, hash y caducidad de sesión, sin base de datos.
- **Integración con PostgreSQL real:** persistencia, restricciones, búsqueda, orden, paginación y cascada.
- **Contrato:** rutas, códigos, errores y protección sin sesión.
- **Frontend:** guion manual de acceso, formularios, búsqueda, ficha, historial y estados.
- **Aceptación:** recorrido completo desde otro dispositivo de la LAN y persistencia tras reiniciar.

La base de datos de pruebas es distinta de la real; las pruebas nunca borran el volumen de datos.

## Casos mínimos

- Login correcto e incorrecto, logout, sesión caducada, acceso sin sesión y límite de intentos.
- Alta, consulta, edición y borrado de cliente y de compra.
- Nombre parcial con distintas mayúsculas; `%` y `_` como texto.
- Teléfono con y sin `+34` en ambos sentidos; `+34` solo; coincidencia solo en otro campo.
- Importe negativo rechazado; `0.00` aceptado; límites y más de dos decimales.
- 0, 5 y 6 elementos; fechas iguales; página fuera de rango.
- Historial aislado por cliente; cliente inexistente.
- Cascada al eliminar un cliente.
- La contraseña no aparece en registros ni en la base de datos en claro.

## Importación

`tests/unit/test_importacion_reglas.py` y `tests/contract/test_importacion.py`: alias, importes, fechas, formatos, coincidencias, duplicados, comprobación sin guardar, archivos rechazados, límites y registros sin datos personales. Los `.xls` de `tests/fixtures/` son datos ficticios. El recorrido en navegador incluye la importación. Resultados: [HANDOFF-004](../coordination/handoffs/HANDOFF-004-importacion-excel.md).

## Pendiente

- [NEEDS CLARIFICATION: D-17 herramientas, versiones, cobertura, accesibilidad y CI.]
- [NEEDS CLARIFICATION: D-13 navegadores objetivo.]

Resultados del 2026-12-28: ver [el informe de entrega](../coordination/handoffs/HANDOFF-001-mvp.md). Comandos en [09-operacion.md](09-operacion.md#pruebas).

## Recorrido en navegador

Usa una instalación desechable con la base de datos en memoria (puerto 8099):

```powershell
$env:POSTGRES_PASSWORD = 'desechable'
$c = 'compose','-p','minicrm-e2e','-f','docker-compose.yml','-f','frontend/tests/compose.e2e.yml'
docker @c up -d --build --wait
$pw = [guid]::NewGuid().ToString('N')
"$pw`n$pw`n" | docker @c exec -T backend python -m app.security.admin
docker run --rm --network minicrm-e2e_default -v "${PWD}/frontend/tests:/e2e" -e "E2E_PASSWORD=$pw" python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f sh /e2e/run.sh
docker @c down
Remove-Item Env:POSTGRES_PASSWORD
```
