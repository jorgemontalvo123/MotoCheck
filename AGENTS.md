# AGENTS.md - Reglas obligatorias para el proyecto MotoCheck

## Contexto del proyecto
- **Proyecto individual**: MotoCheck - Registro y seguimiento de mantenimientos en motocicletas
- **Entrega final**: 12 de diciembre de 2026
- **Sustentación**: 13-19 de diciembre de 2026
- **Alcance acotado**: Una sola interfaz web adaptable a móvil + backend en Python (FastAPI) con persistencia real en SQLite. **Sin app móvil nativa separada** ni extras fuera de alcance (nada de GPS, sensores, pagos ni citas en talleres).
- **Idioma y tono**: Todo texto visible al usuario (interfaz, validaciones, errores, logs, docs) en **español colombiano académico** (Universidad del Valle, Desarrollo de Software II). Tono riguroso, claro y conciso.
- **Eficiencia de tokens**: Respuestas concisas; no repetir archivos completos; indicar solo cambios, decisiones clave y estado.

## Qué SÍ hacer (DO)

### Diseño y arquitectura
- [ ] **Alta cohesión y acoplamiento controlado**: Cada módulo/clase tiene una responsabilidad clara y bien definida
- [ ] **Responsabilidades claras sin capas innecesarias**: No crear interfaces o capas que no aporten valor al proyecto (evitar over-engineering)
- [ ] **Configuración externalizada**: Usar variables de entorno / archivos `.env` para configuración (puertos, BD, etc.). **NUNCA** hardcodear secretos, credenciales, tokens, contraseñas
- [ ] **Consultas parametrizadas**: Usar siempre placeholders/parámetros en consultas SQL para prevenir inyección SQL
- [ ] **Registro consciente de decisiones**: Documentar decisiones de diseño, riesgos identificados y deuda técnica asumida en `DECISIONS.md` o similar

### Reglas de negocio (obligatorias)
- [ ] **Regla 1 - Kilometraje**: El kilometraje de un nuevo mantenimiento >= último kilometraje registrado de esa motocicleta. Se permite igual kilometraje si corresponde a otro servicio realizado en ese momento
- [ ] **Regla 2 - Fecha**: La fecha del mantenimiento <= fecha actual (no fechas futuras)
- [ ] **Validaciones con mensajes claros**: Cada rechazo debe explicar qué dato corregir y por qué

### Pruebas y calidad
- [ ] **Pruebas unitarias**: Cubrir reglas de negocio, casos válidos, inválidos y casos límite (kilometraje igual, fecha hoy, etc.)
- [ ] **Prueba de integración**: Al menos una que verifique la interacción entre componentes (ej: API + BD)
- [ ] **GitHub Actions CI**: Pipeline que se ejecute en `push` y `pull_request` hacia `main`
  - Checkout, setup Python, instalación de dependencias, ejecución de pruebas
  - **NUNCA deshabilitar pruebas para ocultar fallos**
  - Debe generar un artefacto identificable (reporte de pruebas, coverage, etc.)
- [ ] **Dockerfile + .dockerignore**: Reproducibles, multi-stage build si aplica, sin secretos en la imagen
- [ ] **Endpoint GET /health**: Debe responder 200 OK con estado básico (disponibilidad del servicio)
- [ ] **Logs estructurados/útiles**: Usar logging estándar (JSON recomendado), incluir contexto (request_id, timestamp, nivel), **NUNCA loguear contraseñas, tokens, datos sensibles**

### Git y flujo de trabajo
- [ ] **Commits atómicos con Conventional Commits**: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`, `ci:`, `docker:`
- [ ] **Ramas por funcionalidad/cambio**: `feat/...`, `fix/...`, `refactor/...`
- [ ] **Pull Requests obligatorios**: Cada cambio relevante pasa por PR con descripción del problema, cambios, cómo comprobar, y aspectos a revisar
- [ ] **Code Review**: Revisar funcionamiento, diseño, riesgos, complejidad innecesaria
- [ ] **Historial comprensible**: Commits que cuenten una historia coherente

---

## Qué NO hacer (DON'T)

### Alcance y funcionalidad
- ❌ **NO** desarrollar app móvil nativa separada (iOS/Android)
- ❌ **NO** agregar GPS, sensores, diagnóstico automático
- ❌ **NO** implementar compra de repuestos, pagos, pasarelas de pago
- ❌ **NO** implementar reservas de citas en talleres
- ❌ **NO** usar PostgreSQL (el alcance acotado dice SQLite)
- ❌ **NO** agregar autenticación/usuarios si no está en el alcance mínimo (el proyecto es de un solo usuario propietario)

### Diseño y código
- ❌ **NO** crear capas/interfaces innecesarias (Controller → Service → Repository por obligación sin justificación)
- ❌ **NO** aplicar SOLID mecánicamente sin que resuelva un problema real de cambio
- ❌ **NO** hardcodear configuración (puertos, strings de conexión, secretos)
- ❌ **NO** usar concatenación/string interpolation para consultas SQL (siempre parametrizadas)
- ❌ **NO** loguear datos sensibles (passwords, tokens, PII)

### Pruebas y CI
- ❌ **NO** deshabilitar/comentar pruebas para que el pipeline pase en verde
- ❌ **NO** hacer push directo a `main` sin PR (salvo correcciones triviales de docs/ci)
- ❌ **NO** omitir casos límite en pruebas (kilometraje igual, fecha hoy, valores nulos, etc.)
- ❌ **NO** crear pruebas que no protejan reglas de negocio reales

### Docker y despliegue
- ❌ **NO** incluir secretos/credenciales en el Dockerfile o en la imagen
- ❌ **NO** usar `latest` como tag base sin fijar digest/versión
- ❌ **NO** copiar `.git`, `.venv`, `__pycache__`, `.env`, `*.db` al contexto de build (usar `.dockerignore`)
- ❌ **NO** exponer puertos innecesarios

### Git y colaboración
- ❌ **NO** commits tipo "fix", "changes", "update", "wip" sin contexto
- ❌ **NO** mezclar refactor + feature + fix en un mismo commit
- ❌ **NO** dejar ramas stale sin limpiar

---

## Definition of Done (DoD) - Obligatorio para cada incremento

Una tarea/PR se considera **Done** solo si cumple **TODOS** los siguientes criterios:

- [ ] **Código**: Implementado según lo acordado, sin código muerto ni comentarios obsoletos
- [ ] **Pruebas**: Unitarias (casos válidos, inválidos, límite) + al menos 1 integración pasando
- [ ] **Validaciones**: Reglas de negocio aplicadas con mensajes de error claros al usuario
- [ ] **CI**: Pipeline de GitHub Actions en verde (build + tests + controles de calidad)
- [ ] **Artefacto**: Generado y público en la ejecución del workflow (reporte de pruebas, coverage, etc.)
- [ ] **Health check**: Endpoint `GET /health` responde 200 con info básica
- [ ] **Logs**: Estructurados, útiles, sin datos sensibles
- [ ] **Configuración**: Externalizada (variables de entorno), sin secretos en código
- [ ] **Documentación**: README actualizado con cómo ejecutar, probar, y configurar
- [ ] **Code Review**: Aprobado por al menos una revisión (auto-revisión documentada en proyecto individual)
- [ ] **Decisiones/Deuda**: Registradas en `DECISIONS.md` si se tomó deuda técnica consciente
- [ ] **Docker**: `docker build` y `docker run` funcionan, `.dockerignore` correcto

---

## Decisiones y riesgos iniciales registrados

| ID | Decisión / Riesgo | Justificación | Costo / Limitación | Estado |
|---|---|---|---|---|
| D-001 | **Solo interfaz web responsive + FastAPI + SQLite** | Alcance individual, fecha fija 12-dic, foco en prácticas DevOps (CI, Docker, tests, calidad) | No hay app móvil nativa; usuarios móviles usan navegador | ✅ Acordado con docente |
| D-002 | **Sin autenticación/usuarios** | Propietario único, simplifica alcance, foco en reglas de negocio y calidad | No multi-usuario; no hay aislamiento de datos | ✅ Acordado (alcance mínimo) |
| D-003 | **SQLite como persistencia real** | Archivo local, sin servidor aparte, portable, suficiente para alcance | No concurrencia alta, no escalable horizontalmente | ✅ Acordado |
| D-004 | **FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async)** | Moderno, tipado, OpenAPI automático, async nativo, buen ecosistema testing | Curva de aprendizaje si no se conoce; migración de sync a async en tests | ✅ Decidido |
| D-005 | **pytest + httpx (AsyncClient) para tests** | Estándar en FastAPI, soporta async, fixtures potentes | Requiere configuración de base de datos de test separada | ✅ Decidido |
| D-006 | **Docker multi-stage (build + runtime)** | Imagen final ligera, reproducible, ejecuta tests en build | Build más lento en CI; requiere cache de dependencias | ✅ Planificado |
| R-001 | **Riesgo: Fechas y kilometraje con zona horaria / locale** | Validación de fecha "hoy" depende de zona horaria del servidor | Posible discrepancia si usuario en otra zona; mitigar: usar UTC en BD y comparar date() | 🟡 Identificado |
| R-002 | **Riesgo: Pruebas flakys por BD compartida** | Tests de integración usan misma BD que dev si no se aísla | Falsos positivos/negativos; mitigar: BD en memoria o archivo temporal por test session | 🟡 Identificado |
| R-003 | **Riesgo: Deuda técnica por no usar Repository pattern** | Acoplamiento directo de endpoints a SQLAlchemy models | Cambios de BD requieren tocar endpoints; mitigar: capa service delgada si crece | 🟡 Aceptado consciente |
| R-004 | **Riesgo: Sin migraciones (Alembic) en alcance inicial** | SQLite recreado en tests; schema simple | Cambios de schema rompen datos existentes; mitigar: documentar y planificar para v2 | 🟡 Aceptado consciente |

---

## Estructura de proyecto esperada (Bloque 1)

```
MotoCheck/
├── .github/
│   └── workflows/
│       └── ci.yml              # Pipeline CI: test, lint, artifact
├── .venv/                      # Entorno virtual (gitignore)
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app, lifespan, routers
│   ├── config.py               # Settings via pydantic-settings (.env)
│   ├── database.py             # Engine, session, Base, init_db
│   ├── models/
│   │   ├── __init__.py
│   │   ├── motorcycle.py       # SQLAlchemy model
│   │   └── maintenance.py      # SQLAlchemy model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── motorcycle.py       # Pydantic models (request/response)
│   │   └── maintenance.py      # Pydantic models + validadores negocio
│   ├── services/
│   │   ├── __init__.py
│   │   ├── motorcycle_service.py
│   │   └── maintenance_service.py  # Reglas de negocio aquí
│   ├── api/
│   │   ├── __init__.py
│   │   ├── motorcycles.py      # Router CRUD motos
│   │   └── maintenances.py     # Router CRUD mantenimientos
│   └── core/
│       ├── __init__.py
│       ├── exceptions.py       # Excepciones personalizadas
│       └── logging.py          # Config logging estructurado
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Fixtures: client, db_session, override_deps
│   ├── unit/
│   │   ├── test_motorcycle_service.py
│   │   └── test_maintenance_service.py  # Reglas negocio + casos límite
│   └── integration/
│       └── test_api_maintenance_flow.py # Flujo completo API+BD
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── .env.example                # Template sin secretos
├── .gitignore
├── README.md
├── AGENTS.md                   # Este archivo
└── DECISIONS.md                # Registro de decisiones/riesgos/deuda
```