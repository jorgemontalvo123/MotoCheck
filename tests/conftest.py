import asyncio
from datetime import date
from typing import AsyncGenerator

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db_session
from app.models.motorcycle import Motorcycle
from app.models.maintenance import Maintenance
from app.services.motorcycle_service import MotorcycleService
from app.services.maintenance_service import MaintenanceService


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

test_async_session_maker = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def dispose_test_engine():
    yield
    await test_engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with test_async_session_maker() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def motorcycle_service(db_session: AsyncSession) -> MotorcycleService:
    return MotorcycleService(db_session)


@pytest_asyncio.fixture(scope="function")
async def maintenance_service(db_session: AsyncSession) -> MaintenanceService:
    return MaintenanceService(db_session)


@pytest_asyncio.fixture(scope="function")
async def sample_motorcycle(motorcycle_service: MotorcycleService) -> Motorcycle:
    from app.schemas.motorcycle import MotorcycleCreate
    data = MotorcycleCreate(
        brand="Honda",
        model="CB500F",
        year=2022,
        license_plate="ABC-123",
        initial_km=1000,
    )
    return await motorcycle_service.create(data)


@pytest_asyncio.fixture(scope="function")
async def sample_maintenance(maintenance_service: MaintenanceService, sample_motorcycle: Motorcycle) -> Maintenance:
    from app.schemas.maintenance import MaintenanceCreate
    data = MaintenanceCreate(
        motorcycle_id=sample_motorcycle.id,
        service_type="Oil change",
        date=date(2024, 1, 15),
        km=5000,
        description="First service",
    )
    return await maintenance_service.create(data)