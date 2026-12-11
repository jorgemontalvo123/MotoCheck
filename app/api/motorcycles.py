from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.schemas.motorcycle import MotorcycleCreate, MotorcycleResponse, MotorcycleUpdate
from app.services.motorcycle_service import MotorcycleService
from app.core.exceptions import MotoCheckError
from app.core.logging import get_logger

router = APIRouter(prefix="/motorcycles", tags=["motorcycles"])
logger = get_logger(__name__)


def get_motorcycle_service(session: AsyncSession = Depends(get_db_session)) -> MotorcycleService:
    return MotorcycleService(session)


@router.post("", response_model=MotorcycleResponse, status_code=status.HTTP_201_CREATED)
async def create_motorcycle(
    data: MotorcycleCreate,
    service: MotorcycleService = Depends(get_motorcycle_service),
):
    try:
        motorcycle = await service.create(data)
        logger.info("Motocicleta creada", extra={"motorcycle_id": motorcycle.id, "license_plate": motorcycle.license_plate})
        return motorcycle
    except MotoCheckError as e:
        logger.warning("Error al crear motocicleta", extra={"error": e.message, "code": e.code})
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)


@router.get("", response_model=list[MotorcycleResponse])
async def list_motorcycles(
    skip: int = 0,
    limit: int = 100,
    service: MotorcycleService = Depends(get_motorcycle_service),
):
    motorcycles = await service.get_all(skip=skip, limit=limit)
    return motorcycles


@router.get("/{motorcycle_id}", response_model=MotorcycleResponse)
async def get_motorcycle(
    motorcycle_id: int,
    service: MotorcycleService = Depends(get_motorcycle_service),
):
    try:
        return await service.get_by_id(motorcycle_id)
    except MotoCheckError as e:
        logger.warning("Motocicleta no encontrada", extra={"motorcycle_id": motorcycle_id, "error": e.message})
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.patch("/{motorcycle_id}", response_model=MotorcycleResponse)
async def update_motorcycle(
    motorcycle_id: int,
    data: MotorcycleUpdate,
    service: MotorcycleService = Depends(get_motorcycle_service),
):
    try:
        motorcycle = await service.update(motorcycle_id, data)
        logger.info("Motocicleta actualizada", extra={"motorcycle_id": motorcycle.id})
        return motorcycle
    except MotoCheckError as e:
        status_code = status.HTTP_404_NOT_FOUND if e.code == "NOT_FOUND" else status.HTTP_400_BAD_REQUEST
        logger.warning("Error al actualizar motocicleta", extra={"motorcycle_id": motorcycle_id, "error": e.message, "code": e.code})
        raise HTTPException(status_code=status_code, detail=e.message)


@router.delete("/{motorcycle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_motorcycle(
    motorcycle_id: int,
    service: MotorcycleService = Depends(get_motorcycle_service),
):
    try:
        await service.delete(motorcycle_id)
        logger.info("Motocicleta eliminada", extra={"motorcycle_id": motorcycle_id})
    except MotoCheckError as e:
        logger.warning("Error al eliminar motocicleta", extra={"motorcycle_id": motorcycle_id, "error": e.message})
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)