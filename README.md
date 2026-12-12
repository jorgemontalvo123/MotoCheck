# MotoCheck API

API para registro y seguimiento de mantenimientos de motocicletas, desarrollada con FastAPI, SQLAlchemy 2.0 (async) y SQLite.

## Características

- **CRUD de motocicletas**: Registrar, listar, consultar, actualizar y eliminar motocicletas
- **CRUD de mantenimientos**: Registrar, listar, consultar, actualizar y eliminar mantenimientos
- **Reglas de negocio**:
  - Regla 1: Kilometraje de nuevo mantenimiento ≥ último kilometraje registrado (se permite igual kilometraje para servicios del mismo día)
  - Regla 2: Fecha del mantenimiento ≤ fecha actual (no fechas futuras)
- **Health Check**: Endpoint `GET /health` para monitoreo de disponibilidad
- **Logging estructurado**: Logs en JSON con ID de solicitud, sin datos sensibles
- **Configuración externalizada**: Variables de entorno mediante archivo `.env`
- **Pruebas**: Unitarias para reglas de negocio + integración para flujos API
- **CI/CD**: Pipeline GitHub Actions con linting, type checking, pruebas y build Docker
- **Docker**: Build multi-etapa para imagen de producción ligera

## Inicio rápido

### Prerrequisitos

- Python 3.12+
- Docker (opcional)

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

La API estará disponible en `http://localhost:8000`

Documentación de la API:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Ejecutar pruebas

```bash
# Todas las pruebas con cobertura
pytest tests/ -v --cov=app --cov-report=term-missing

# Solo pruebas unitarias
pytest tests/unit/ -v

# Solo pruebas de integración
pytest tests/integration/ -v
```

### Ejecutar con Docker

```bash
# Construir imagen
docker build -t motocheck .

# Ejecutar contenedor
docker run -d --name motocheck -p 8000:8000 motocheck

# Verificar salud
curl http://localhost:8000/health

# Ver logs
docker logs motocheck

# Detener y eliminar
docker stop motocheck && docker rm motocheck
```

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

## Ejemplos de uso

### Crear una motocicleta

```bash
curl -X POST http://localhost:8000/motorcycles \
  -H "Content-Type: application/json" \
  -d '{
    "brand": "Honda",
    "model": "CB500F",
    "year": 2022,
    "license_plate": "ABC-123",
    "initial_km": 1000
  }'
```

### Crear un mantenimiento

```bash
curl -X POST http://localhost:8000/maintenances \
  -H "Content-Type: application/json" \
  -d '{
    "motorcycle_id": 1,
    "service_type": "Oil change",
    "date": "2024-01-15",
    "km": 5000,
    "description": "First service"
  }'
```

### Listar mantenimientos de una motocicleta

```bash
curl http://localhost:8000/maintenances/motorcycle/1
```

## Validación de reglas de negocio

La API aplica dos reglas de negocio con mensajes de error claros:

1. **Regla de kilometraje**: El kilometraje del nuevo mantenimiento debe ser ≥ al último registrado para esa motocicleta
   - Error: `El kilometraje X es inferior al último registrado (Y) para esta motocicleta...`
   - Se permite igual kilometraje si corresponde a otro servicio el mismo día

2. **Regla de fecha**: La fecha del mantenimiento no puede ser posterior a la fecha actual
   - Error: `La fecha del mantenimiento (X) no puede ser posterior a la fecha actual (Y).`

## Estructura del proyecto

```
MotoCheck/
├── app/
│   ├── api/           # Routers FastAPI
│   ├── core/          # Excepciones, logging
│   ├── models/        # Modelos SQLAlchemy
│   ├── schemas/       # Esquemas Pydantic + validadores
│   ├── services/      # Lógica de negocio
│   ├── config.py      # Configuración (pydantic-settings)
│   ├── database.py    # Motor/ sesión SQLAlchemy async
│   └── main.py        # App FastAPI, lifespan, routers
├── tests/
│   ├── unit/          # Pruebas unitarias (reglas de negocio)
│   ├── integration/   # Pruebas de integración (API + BD)
│   └── conftest.py    # Fixtures pytest
├── .github/workflows/ # Pipeline CI
├── Dockerfile         # Build multi-etapa Docker
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── AGENTS.md
├── DECISIONS.md
└── README.md
```

## Prácticas de desarrollo

- **Conventional Commits**: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`, `ci:`, `docker:`
- **Ramas**: `feat/...`, `fix/...`, `refactor/...`
- **Pull Requests**: Obligatorios para cambios a main
- **Code Review**: Auto-revisión documentada en proyecto individual
- **Definition of Done**: Todos los criterios en AGENTS.md deben cumplirse

## Licencia

MIT