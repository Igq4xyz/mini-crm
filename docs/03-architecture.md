# Arquitectura

## Vista de componentes

```text
Navegador en la LAN de confianza
        │ HTTP, un único origen
        ▼
Punto de entrada web ── /     → Frontend (HTML/CSS/JavaScript)
                    └─ /api  → Backend FastAPI (validación y negocio)
                                        │ acceso a datos
                                        ▼
                                   PostgreSQL
```

El punto de entrada es Nginx, en el servicio `frontend`: es el único puerto publicado. [`docker-compose.yml`](../docker-compose.yml) define `db`, `backend` y `frontend`; los datos están en el volumen `minicrm_pgdata`.

## Responsabilidades

- **Frontend:** vistas, formularios y consumo de la API; no accede a PostgreSQL.
- **Backend:** HTTP, autenticación, validación, reglas y acceso a datos; no genera la interfaz.
- **Database:** datos, relaciones y restricciones; sin lógica de interfaz.
- **Docker Compose:** ejecución y comunicación entre servicios, cuando se autorice.

La [importación](../specs/002-importacion-excel/plan.md) añade en el backend `lectores/`, que trata los archivos subidos como datos no confiables. Nginx admite archivos de hasta 2200 kB solo en `/api/importaciones/`.

## Organización prevista

`frontend/`, `backend/` y `database/` son áreas independientes. Dentro del backend: transporte HTTP → casos de uso → persistencia. La estructura propuesta está en [plan.md](../specs/001-mini-crm-mvp/plan.md#project-structure).

## Seguridad y riesgo aceptado

**Confirmado:** acceso por HTTP, solo en una LAN de confianza, con una cuenta local. El usuario acepta que el tráfico no está cifrado.

**Riesgo:** quien pueda observar o intervenir el tráfico de la red puede leer la contraseña, la cookie de sesión y los datos de clientes y compras, suplantar la sesión o alterar peticiones y respuestas. El inicio de sesión no protege frente a esto.

**Condiciones de la aceptación:**

| Condición | Estado |
| --- | --- |
| Uso solo en LAN de confianza | Confirmada |
| Sin redirección de puertos, túneles ni exposición a Internet | PROPUESTA |
| Sin uso desde Wi-Fi de invitados o redes públicas | PROPUESTA |
| Contraseña no reutilizada en otros servicios | PROPUESTA |
| Firewall de Windows solo en perfil privado; PostgreSQL sin puerto publicado | PROPUESTA (D-13) |

Si cambia alguna condición, hay que volver a decidir sobre HTTPS antes de seguir usando la aplicación.

El diseño de contraseña y sesión es una propuesta: [plan.md](../specs/001-mini-crm-mvp/plan.md#diseño-de-acceso-y-sesión-propuesto) (D-09). Ni la contraseña ni los secretos de base de datos se guardan en el repositorio.

## Decisiones abiertas

- [NEEDS CLARIFICATION: D-11 controlador/ORM y migraciones.]
- [NEEDS CLARIFICATION: D-12 mecanismo de mismo origen.]
- [NEEDS CLARIFICATION: D-13 puertos, dirección del anfitrión y firewall.]
- [NEEDS CLARIFICATION: D-19 backups, restauración y actualizaciones de PostgreSQL.]
