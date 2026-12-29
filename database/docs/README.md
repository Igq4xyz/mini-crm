# Documentación de database

Responsabilidad: persistencia PostgreSQL, tablas, relaciones, restricciones, índices y cambios de esquema versionados. Diseño inicial: [`../../docs/04-data-model.md`](../../docs/04-data-model.md).

Migraciones Alembic en `migrations/versions/`, aplicadas al arrancar el backend. No hay datos semilla (`seeds/` vacía). Copias: [backup.md](backup.md). La skill `supabase-postgres-best-practices` se consulta solo para recomendaciones compatibles con PostgreSQL local; no se añade Supabase ni dependencias suyas.
