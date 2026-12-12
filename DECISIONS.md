# Registro de Decisiones, Riesgos y Deuda Técnica

## Decisiones

| ID | Decisión | Fecha | Contexto / Justificación | Alternativas Consideradas | Estado |
|----|----------|-------|------------------------|------------------------|--------|
| D-001 | Interfaz web responsive única + FastAPI + SQLite | 2026-11-11 | Proyecto individual, fecha fija 12-dic, foco en prácticas DevOps (CI, Docker, pruebas, calidad). Docente recomendó no desarrollar app móvil nativa. | App móvil nativa (iOS/Android), PostgreSQL | ✅ Aceptada |
| D-002 | Sin autenticación / usuario único | 2026-11-11 | Reducción de alcance: propietario único, simplifica desarrollo, enfoca en reglas de negocio y calidad. | JWT auth, registro de usuarios | ✅ Aceptada |
| D-003 | SQLite como persistencia | 2026-11-11 | Archivo local, sin servidor aparte, portable, suficiente para el alcance. | PostgreSQL, MySQL | ✅ Aceptada |
| D-004 | FastAPI + Pydantic v2 + SQLAlchemy 2.0 (async) | 2026-11-11 | Moderno, tipado seguro, OpenAPI automático, async nativo, buen ecosistema de pruebas. | Flask, Django, FastAPI sync | ✅ Aceptada |
| D-005 | pytest + httpx AsyncClient para pruebas | 2026-11-11 | Estándar en FastAPI, soporta async, fixtures potentes. | unittest, requests | ✅ Aceptada |
| D-006 | Build Docker multi-etapa (builder + runtime) | 2026-11-11 | Imagen final ligera, reproducible, ejecuta pruebas en build. | Single-stage, solo build args | ✅ Aceptada |
| D-007 | Logging JSON estructurado con request IDs | 2026-11-11 | Requisito de observabilidad, correlación de solicitudes, sin datos sensibles. | Logs texto plano, syslog | ✅ Aceptada |
| D-008 | Reglas de negocio en capa de servicio (no en schema) | 2026-11-11 | Reglas requieren acceso a BD (último km), schemas solo validan formato de entrada. | Toda validación en Pydantic | ✅ Aceptada |
| D-009 | Sin patrón Repository - SQLAlchemy directo en servicios | 2026-11-11 | Alcance pequeño, agrega abstracción sin beneficio inmediato. Aceptada como deuda técnica (R-003). | Patrón Repository, Unit of Work | 🟡 Aceptada como deuda |
| D-010 | Sin migraciones Alembic en v1 | 2026-11-11 | SQLite recreado en pruebas, esquema simple. Documentado para v2. | Alembic desde inicio | 🟡 Aceptada como deuda |

---

## Riesgos

| ID | Riesgo | Impacto | Probabilidad | Mitigación | Estado |
|----|--------|---------|--------------|------------|--------|
| R-001 | Validación fecha/km con zona horaria/locale | Medio | Medio | Usar UTC en BD, comparar solo `date()`, documentar suposición | 🟡 Monitoreo |
| R-002 | Pruebas flakys por estado compartido de BD | Alto | Medio | SQLite en memoria por sesión de prueba, aislamiento de fixtures | 🟡 Mitigado en conftest |
| R-003 | Deuda técnica: sin patrón Repository | Medio | Alto | Acoplamiento endpoints a modelos SQLAlchemy; aceptar para v1, planear v2 | 🟡 Aceptado |
| R-004 | Sin migraciones - cambios de esquema rompen datos | Bajo | Medio | Documentar cambios de esquema, planear Alembic para v2 | 🟡 Aceptado |
| R-005 | Falsos positivos/negativos en pipeline CI | Alto | Bajo | Pruebas deterministas, versión Python fija, cache de dependencias | 🟢 Mitigado |
| R-006 | Fallos build Docker en CI (red, cache) | Medio | Bajo | Multi-etapa con imágenes base fijadas, cache Buildx | 🟢 Mitigado |

---

## Deuda Técnica

| ID | Ítem de Deuda | Origen | Costo / Interés | Plan de Pago | Estado |
|----|---------------|--------|-----------------|--------------|--------|
| TD-001 | Sin patrón Repository | D-009 | Cambios a esquema BD requieren tocar servicios + endpoints | Agregar capa Repository en v2 cuando crezca alcance | 🟡 Planificado v2 |
| TD-002 | Sin migraciones Alembic | D-010 | Cambios de esquema requieren SQL manual o recrear BD | Agregar Alembic en v2 antes de evolución de esquema | 🟡 Planificado v2 |
| TD-003 | Sin autenticación | D-002 | No soporta multi-usuario; sin aislamiento de datos | Agregar auth si se requiere multi-usuario | 🟡 Aceptada |
| TD-004 | Límites de concurrencia SQLite | D-003 | No apto para escritores concurrentes | Migrar a PostgreSQL si se requiere | 🟡 Aceptada |
| TD-005 | Health check solo verifica proceso, no BD | D-007 | Falsos positivos si BD corrupta | Extender `/health` para verificar conectividad BD en v2 | 🟡 Planificado v2 |

---

## Registros de Decisiones de Arquitectura (estilo ADR)

### ADR-001: Pila Tecnológica
**Estado**: Aceptada
**Fecha**: 2026-11-11
**Decisión**: FastAPI + Pydantic v2 + SQLAlchemy 2.0 async + SQLite + pytest + Docker
**Consecuencias**:
- Positivas: Tipado seguro, docs automáticas, async moderno, BD portable
- Negativas: Curva de aprendizaje si equipo no conoce; pruebas async requieren pytest-asyncio

### ADR-002: Aplicación de Reglas de Negocio
**Estado**: Aceptada
**Fecha**: 2026-11-11
**Decisión**: Aplicar en capa de servicio con excepciones personalizadas, mensajes de error claros
**Consecuencias**:
- Positivas: Reglas centralizadas, testeables en aislamiento, API retorna 400 con detalle
- Negativas: Servicios dependen de sesión BD; más difícil test unitaria sin BD (mitigado con SQLite en memoria)

### ADR-003: Sin Patrón Repository (Por Ahora)
**Estado**: Aceptada con Deuda
**Fecha**: 2026-11-11
**Decisión**: Uso directo de SQLAlchemy en servicios
**Consecuencias**:
- Positivas: Menos boilerplate, desarrollo inicial más rápido
- Negativas: Acoplamiento fuerte a ORM; cambios de esquema se propagan a servicios

### ADR-004: Configuración vía .env + pydantic-settings
**Estado**: Aceptada
**Fecha**: 2026-11-11
**Decisión**: Toda configuración externalizada, sin valores hardcodeados
**Consecuencias**:
- Positivas: Cumple 12-factor, configuración por entorno fácil, sin secretos en código
- Negativas: Requiere gestión de archivo `.env` (plantilla provista)

### ADR-005: Logging Estructurado
**Estado**: Aceptada
**Fecha**: 2026-11-11
**Decisión**: Logs JSON con request_id, timestamp, nivel; sin datos sensibles
**Consecuencias**:
- Positivas: Correlacionables, parseables, listos para producción
- Negativas: Ligeramente más verbosos que logs de texto

---

## Historial de Cambios

| Fecha | Autor | Cambio | IDs Relacionados |
|-------|-------|--------|------------------|
| 2026-11-11 | Jorge Montalvo | Configuración inicial del proyecto, todos los archivos del Bloque 1 creados | D-001 a D-010, R-001 a R-006, TD-001 a TD-005 |

---

## Resumen del Estado del Proyecto (Bloques 1-5)

| Bloque | Descripción | Estado |
|--------|-------------|--------|
| **Bloque 1** | Estructura base FastAPI + SQLite, entidades Motocicleta/Mantenimiento, CRUD, reglas de negocio, GET /health, logs estructurados | ✅ Completado |
| **Bloque 2** | Pruebas unitarias (casos válidos, rechazo, límites) + prueba de integración + workflow GitHub Actions | ✅ Completado |
| **Bloque 3** | Dockerfile multi-etapa + .dockerignore reproducible | ✅ Completado |
| **Bloque 4** | Verificación disponibilidad (/health) + logs útiles + escenario fallo controlado | ✅ Completado |
| **Bloque 5** | README.md y documentación académica (problema, recorrido, configuración, decisiones, riesgos, deuda, CI/CD) | ✅ Completado |

**Total pruebas**: 22 (14 unitarias + 8 integración) — **Todas pasan**  
**Linting**: Ruff ✅ | **Type checking**: MyPy ✅  
**Dockerfile**: Listo (requiere Docker Desktop corriendo)  
**CI/CD**: Workflow GitHub Actions configurado (`.github/workflows/ci.yml`)