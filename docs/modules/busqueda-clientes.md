# Módulo: búsqueda de clientes

## Objetivo
Encontrar clientes por nombre o teléfono mientras se escribe.

## Responsabilidades
Recibir el criterio desde la interfaz, validarlo y devolver las coincidencias.

## Entradas
Un criterio de nombre (máx. 250) o de teléfono (máx. 30). Vacío muestra el listado completo. No hay mínimo de caracteres.

## Salidas
Lista de clientes, de más reciente a más antiguo, cinco por página.

## Reglas de negocio
- Nombre: el texto es prefijo del valor completo de `nombre` o de `apellidos`, sin distinguir mayúsculas. No encuentra el texto en mitad del campo, un segundo apellido ni "nombre apellido" juntos.
- Los acentos se distinguen. [NEEDS CLARIFICATION: D-08 si deben ignorarse.]
- Teléfono: solo el campo teléfono; se ignoran separadores y el prefijo `+34`.
- Teléfono: si hay coincidencias exactas, solo esas; si no, las que contienen la secuencia de dígitos. Detalle en `04-data-model.md`.

## Interfaz
- Actualiza al escribir, con 250 ms de espera. El botón Buscar y Enter buscan al momento.
- Cambiar el texto o el tipo vuelve a la primera página.
- Las respuestas de consultas anteriores se descartan.

## Casos de uso
1. Buscar por nombre.
2. Buscar por teléfono.
3. Abrir una ficha desde los resultados.

## Criterios de aceptación
Ver US3 en la spec.

## Errores posibles
No autenticado; criterio no válido; fallo de persistencia o de conexión.

## Dependencias
Login, clientes, API, PostgreSQL y frontend.
