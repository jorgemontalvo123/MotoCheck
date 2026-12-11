from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.schemas.maintenance import MaintenanceCreate, MaintenanceResponse, MaintenanceUpdate
from app.services.maintenance_service import MaintenanceService
from app.core.exceptions import MotoCheckError
from app.core.logging import get_logger

router = APIRouter(prefix="/maintenances", tags=["maintenances"])
logger = get_logger(__name__)


def get_maintenance_service(session: AsyncSession = Depends(get_db_session)) -> MaintenanceService:
    return MaintenanceService(session)


@router.post("", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
async def create_maintenance(
    data: MaintenanceCreate,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    try:
        maintenance = await service.create(data)
        logger.info(
            "Mantenimiento creado",
            extra={
                "maintenance_id": maintenance.id,
                "motorcycle_id": maintenance.motorcycle_id,
                "km": maintenance.km,
                "date": str(maintenance.date),
            },
        )
        return maintenance
    except MotoCheckError as e:
        status_code = (
            status.HTTP_404_NOT_FOUND if e.code == "NOT_FOUND"
            else status.HTTP_400_BAD_REQUEST
        )
        logger.warning("Error al crear mantenimiento", extra={"error": e.message, "code": e.code})
        raise HTTPException(status_code=status_code, detail=e.message)


@router.get("", response_model=list[MaintenanceResponse])
async def list_maintenances(
    skip: int = 0,
    limit: int = 100,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    return await service.get_all(skip=skip, limit=limit)


@router.get("/motorcycle/{motorcycle_id}", response_model=list[MaintenanceResponse])
async def list_maintenances_by_motorcycle(
    motorcycle_id: int,
    skip: int = 0,
    limit: int = 100,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    try:
        return await service.get_by_motorcycle(motorcycle_id, skip=skip, limit=limit)
    except MotoCheckError as e:
        logger.warning("Motocicleta no encontrada para mantenimientos", extra={"motorcycle_id": motorcycle_id, "error": e.message})
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.get("/{maintenance_id}", response_model=MaintenanceResponse)
async def get_maintenance(
    maintenance_id: int,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    try:
        return await service.get_by_id(maintenance_id)
    except MotoCheckError as e:
        logger.warning("Mantenimiento no encontrado", extra={"maintenance_id": maintenance_id, "error": e.message})
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.patch("/{maintenance_id}", response_model=MaintenanceResponse)
async def update_maintenance(
    maintenance_id: int,
    data: MaintenanceUpdate,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    try:
        maintenance = await service.update(maintenance_id, data)
        logger.info("Mantenimiento actualizado", extra={"maintenance_id": maintenance.id})
        return maintenance
    except MotoCheckError as e:
        status_code = (
            status.HTTP_404_NOT_FOUND if e.code == "NOT_FOUND"
            else status.HTTP_400_BAD_REQUEST
        )
        logger.warning("Error al actualizar mantenimiento", extra={"maintenance_id": maintenance_id, "error": e.message, "code": e.code})
        raise HTTPException(status_code=status_code, detail=e.message)


@router.delete("/{maintenance_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_maintenance(
    maintenance_id: int,
    service: MaintenanceService = Depends(get_maintenance_service),
):
    try:
        await service.delete(maintenance_id)
        logger.info("Mantenimiento eliminado", extra={"maintenance_id": maintenance_id})
    except MotoCheckError as e:
        logger.warning("Error al eliminar mantenimiento", extra={"maintenance_id": maintenance_id, "error": e.message})
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)