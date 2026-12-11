from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.database import init_db, close_db
from app.api import motorcycles, maintenances, web
from app.core.exceptions import MotoCheckError
from app.core.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Aplicación iniciando")
    await init_db()
    logger.info("Base de datos inicializada")
    yield
    logger.info("Aplicación finalizando")
    await close_db()
    logger.info("Conexiones a base de datos cerradas")


app = FastAPI(
    title="MotoCheck API",
    description="API para registro y seguimiento de mantenimientos de motocicletas",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", "")
    if not request_id:
        import uuid
        request_id = str(uuid.uuid4())[:8]

    request.state.request_id = request_id

    logger = get_logger("app.request")
    logger.info("Solicitud iniciada", extra={"request_id": request_id, "method": request.method, "url": str(request.url)})

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id
    logger.info("Solicitud completada", extra={"request_id": request_id, "status_code": response.status_code})

    return response


@app.exception_handler(MotoCheckError)
async def motochek_error_handler(request: Request, exc: MotoCheckError):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning("Error de negocio", extra={"request_id": request_id, "error": exc.message, "code": exc.code})
    status_code = 404 if exc.code == "NOT_FOUND" else 400
    return JSONResponse(
        status_code=status_code,
        content={"detail": exc.message, "code": exc.code},
    )


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok", "service": "motocheck-api", "mensaje": "Servicio disponible"}


app.include_router(motorcycles.router)
app.include_router(maintenances.router)
app.include_router(web.router)