# MotoCheck

Sistema integral para registro y seguimiento de mantenimientos de motocicletas. Ofrece una API REST y una interfaz web responsiva, desarrollada con FastAPI, SQLAlchemy 2.0 (async) y SQLite.

## Características

- **Interfaz web adaptable**: Inicio, listado y detalle de motocicletas (`/motos`), historial y formularios de mantenimientos, navegación lateral colapsable y diseño mobile-first
- **API REST completa**: CRUD de motocicletas y mantenimientos con validación de reglas de negocio
- **Reglas de negocio**:
  - Regla 1: Kilometraje de nuevo mantenimiento ≥ último kilometraje registrado (se permite igual kilometraje para servicios del mismo día)
  - Regla 2: Fecha del mantenimiento ≤ fecha actual (no fechas futuras)
- **Health Check**: Endpoint `GET /health` para monitoreo de disponibilidad
- **Logging estructurado**: Logs en JSON con ID de solicitud, sin datos sensibles
- **Configuración externalizada**: Variables de entorno mediante archivo `.env`
- **Pruebas**: Unitarias para reglas de negocio + integración para flujos API y vistas web
- **CI/CD**: Pipeline GitHub Actions con linting (ruff), type checking (mypy), pruebas y build Docker
- **Docker**: Build multi-etapa para imagen de producción ligera

## Necesidad que atiende MotoCheck

Llevar el control de mantenimientos de motocicletas en hojas de cálculo o notas sueltas suele provocar registros inconsistentes, olvidos de revisiones clave o datos imposibles (como fechas futuras o kilometrajes menores al último servicio). MotoCheck centraliza el registro de motocicletas y su historial de mantenimientos tanto desde una API REST como desde una interfaz web, aplicando validaciones automáticas en el servidor para mantener un historial confiable y auditable.

## Decisiones principales

- **FastAPI + SQLAlchemy asíncrono (`aiosqlite`) y SQLite:** permite una API tipada con validación automática de esquemas, documentación interactiva y persistencia local ligera sin requerir un servidor de base de datos externo en el alcance actual.
- **Reglas de negocio en la capa de servicios:** las validaciones de kilometraje ($\ge$ último registro, permitiendo igual kilometraje en servicios del mismo día) y fecha ($\le$ fecha actual) se centralizan en servicios para que tanto los endpoints de la API como las rutas web apliquen las mismas reglas.
- **Interfaz web con Jinja2 y mensajes flash de un solo uso:** se entrega una interfaz ligera integrada con el mismo backend para gestionar motos y mantenimientos en el navegador sin añadir una capa frontend separada innecesaria.
- **Persistencia de SQLite mediante volumen en Docker:** dado que los contenedores son efímeros, la base de datos se desacopla montando el directorio `./data` en `/app/data` y configurando `DATABASE_URL`, de modo que los registros sobreviven al reiniciar o recrear el contenedor.
- **Flujo de trabajo con ramas, Pull Requests y CI:** los cambios se desarrollan en ramas de trabajo, se revisan mediante Pull Requests hacia `main` y se validan automáticamente con pruebas y comprobaciones en GitHub Actions antes de integrarse.

## Inicio rápido

### Prerrequisitos

- Python 3.12+
- Docker 

### Desarrollo local

```bash
# Clonar y entrar al proyecto
git clone <repo-url>
cd MotoCheck

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt -r requirements-dev.txt

# Copiar plantilla de entorno
cp .env.example .env

# Ejecutar la aplicación (las tablas se crean automáticamente al iniciar)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La aplicación estará disponible en `http://localhost:8000`

- **Interfaz web**: `http://localhost:8000/`
- **Documentación API (Swagger UI)**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Health Check**: `http://localhost:8000/health`

### Ejecutar pruebas

```bash
# Todas las pruebas con cobertura
pytest tests/ -v --cov=app --cov-report=term-missing

# Solo pruebas unitarias
pytest tests/unit/ -v

# Solo pruebas de integración
pytest tests/integration/ -v
```

### Ejecutar con Docker (persistencia de datos)

```bash
# Construir imagen
docker build -t motocheck:1.0 .

# Ejecutar con volumen para persistencia de SQLite
docker run -d \
  --name motocheck \
  -p 8000:8000 \
  -v ./data:/app/data \
  -e DATABASE_URL="sqlite+aiosqlite:///./data/motocheck.db" \
  motocheck:1.0

# Verificar salud
curl http://localhost:8000/health

# Ver logs
docker logs motocheck

# Detener y eliminar
docker stop motocheck && docker rm motocheck
```

El volumen `./data:/app/data` asegura que la base de datos SQLite (`motocheck.db`) persista entre reinicios del contenedor.

### Variables de entorno

| Variable | Descripción | Valor por defecto |
|----------|-------------|-------------------|
| `APP_HOST` | Host de escucha | `0.0.0.0` |
| `APP_PORT` | Puerto de escucha | `8000` |
| `APP_ENV` | Entorno | `development` |
| `DATABASE_URL` | Cadena de conexión SQLite | `sqlite+aiosqlite:///./motocheck.db` |
| `LOG_LEVEL` | Nivel de log | `INFO` |
| `LOG_FORMAT` | Formato de log (json/text) | `json` |

## Endpoints de la API

### Motocicletas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/motorcycles` | Crear motocicleta |
| GET | `/motorcycles` | Listar motocicletas |
| GET | `/motorcycles/{id}` | Consultar motocicleta por ID |
| PATCH | `/motorcycles/{id}` | Actualizar motocicleta |
| DELETE | `/motorcycles/{id}` | Eliminar motocicleta |

### Mantenimientos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/maintenances` | Crear mantenimiento |
| GET | `/maintenances` | Listar todos los mantenimientos |
| GET | `/maintenances/motorcycle/{motorcycle_id}` | Listar mantenimientos de una motocicleta |
| GET | `/maintenances/{id}` | Consultar mantenimiento por ID |
| PATCH | `/maintenances/{id}` | Actualizar mantenimiento |
| DELETE | `/maintenances/{id}` | Eliminar mantenimiento |

### Salud

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/health` | Verificación de disponibilidad |

## Rutas de la interfaz web

| Ruta | Descripción |
|------|-------------|
| `/` | Inicio (dashboard con actividad reciente) |
| `/motos` | Listado de motocicletas con tarjetas interactivas |
| `/motos/nueva` | Formulario registrar motocicleta |
| `/motos/{id}` | Detalle de motocicleta + historial de mantenimientos |
| `/motos/{id}/editar` | Formulario editar motocicleta |
| `/motos/{id}/mantenimientos/nuevo` | Formulario registrar mantenimiento |
| `/mantenimientos/{id}/editar` | Formulario editar mantenimiento |

## Validación de reglas de negocio

La API y la interfaz web aplican dos reglas de negocio con mensajes de error claros en español colombiano:

1. **Regla de kilometraje**: El kilometraje del nuevo mantenimiento debe ser ≥ al último registrado para esa motocicleta
   - Error: `El kilometraje X es inferior al último registrado (Y) para esta motocicleta...`
   - Se permite igual kilometraje si corresponde a otro servicio el mismo día

2. **Regla de fecha**: La fecha del mantenimiento no puede ser posterior a la fecha actual
   - Error: `La fecha del mantenimiento (X) no puede ser posterior a la fecha actual (Y).`

## Estructura del proyecto

```
MotoCheck/
├── app/
│   ├── api/           # Routers FastAPI (motorcycles, maintenances, web)
│   ├── core/          # Excepciones, logging
│   ├── models/        # Modelos SQLAlchemy
│   ├── schemas/       # Esquemas Pydantic + validadores
│   ├── services/      # Lógica de negocio
│   ├── config.py      # Configuración (pydantic-settings)
│   ├── database.py    # Motor/ sesión SQLAlchemy async
│   └── main.py        # App FastAPI, lifespan, routers
├── tests/
│   ├── unit/          # Pruebas unitarias (reglas de negocio)
│   ├── integration/   # Pruebas de integración (API + BD + vistas web)
│   └── conftest.py    # Fixtures pytest
├── .github/workflows/ # Pipeline CI
├── Dockerfile         # Build multi-etapa Docker
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── README.md
```

## Prácticas de desarrollo

- **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`, `ci:`, `docker:`
- **Ramas**: `feat/...`, `fix/...`, `refactor/...`
- **Pull Requests**: Obligatorios para cambios a main
- **Code Review**: Auto-revisión documentada en proyecto individual

## Licencia

MIT
