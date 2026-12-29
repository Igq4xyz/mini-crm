# Mini CRM

Aplicación web local para gestionar clientes y sus compras. Incluye una interfaz HTML, CSS y JavaScript, una API REST con FastAPI y persistencia PostgreSQL. Los servicios se ejecutan con Docker Compose.

## Características implementadas

- Acceso con una cuenta local `jefe` y contraseña configurable.
- Alta, consulta, edición y eliminación de clientes y compras.
- Búsqueda activa de clientes por inicio de nombre o apellido, y por teléfono.
- Ficha de cliente e historial de compras con orden y paginación.
- Importación de clientes y compras desde `.xlsx`, `.xls` y `.csv`, con vista previa, validación por fila e informe descargable.
- Base de datos PostgreSQL con migraciones Alembic.

## Tecnologías

- Python 3.13, FastAPI, SQLAlchemy y Alembic.
- PostgreSQL 17.
- HTML, CSS, JavaScript y Nginx.
- Docker y Docker Compose.
- Pruebas backend con pytest; recorrido de interfaz con Playwright.

Las dependencias Python del backend están fijadas en [`backend/requirements.txt`](backend/requirements.txt); las dependencias de desarrollo y pruebas se declaran en [`backend/requirements-dev.txt`](backend/requirements-dev.txt). No hay dependencias npm: el frontend se sirve con Nginx.

## Capturas

Hay capturas de pruebas en `frontend/tests/`, pero no se incluyen aquí como imágenes de presentación.

## Requisitos previos

- Windows con Docker Desktop y Docker Compose.
- PowerShell.

## Instalación y configuración

Desde la raíz del proyecto, crea `.env` a partir del ejemplo y establece una contraseña larga y aleatoria para PostgreSQL:

```powershell
Copy-Item .env.example .env
notepad .env
```

Configura `POSTGRES_PASSWORD`. `CRM_PORT` es opcional; por defecto la aplicación usa el puerto `8080`.

Docker Compose instala las dependencias Python durante la construcción de la imagen del backend. `.env` solo contiene configuración local; no instala paquetes. Para instalar las dependencias del backend fuera de Docker, con Python 3.13 disponible, ejecuta desde la raíz:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
```

## Ejecución

Construye e inicia los servicios:

```powershell
docker compose up -d --build --wait
```

Establece la contraseña de acceso para la cuenta `jefe`:

```powershell
docker compose exec backend python -m app.security.admin
```

Abre <http://localhost:8080>. Para detener los servicios conservando los datos:

```powershell
docker compose stop
```

Las migraciones se aplican al iniciar el backend. La base de datos se conserva en un volumen de Docker. No uses `docker compose down -v` si quieres conservarla.

El despliegue documentado es HTTP en una red local de confianza; el tráfico no está cifrado. Los pasos de acceso desde otros dispositivos están en [docs/09-operacion.md](docs/09-operacion.md).

## Estructura

```text
backend/      API, reglas de negocio y pruebas
database/     migraciones, seed de demostración y documentación
frontend/     interfaz, Nginx, plantillas CSV y pruebas de navegador
docs/         documentación general y especificaciones por módulo
specs/        especificaciones, planes y tareas SDD
coordination/ tareas, entregas e informes de revisión
```

## Importación y exportación

La importación admite `.xlsx`, `.xls` y `.csv`, un archivo por tipo de datos. Se comprueba antes de confirmar; las filas válidas se procesan y las filas con errores se informan. Los clientes se relacionan por email o teléfono coincidente; las compras se asocian con clientes existentes. Hay plantillas CSV descargables desde la pantalla de importación.

La interfaz permite descargar un informe CSV del resultado de cada importación. No se encontró una función de exportación general de clientes o compras.

## Autor y créditos

Proyecto personal de **Izan**. Se desarrolló siguiendo Spec-Driven Development (SDD), con herramientas de IA —ChatGPT, Claude Code y Codex— como apoyo al trabajo.
