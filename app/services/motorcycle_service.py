from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.motorcycle import Motorcycle
from app.schemas.motorcycle import MotorcycleCreate, MotorcycleUpdate
from app.core.exceptions import NotFoundError, ConflictError


class MotorcycleService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: MotorcycleCreate) -> Motorcycle:
        existing = await self.session.execute(
            select(Motorcycle).where(Motorcycle.license_plate == data.license_plate)
        )
        if existing.scalar_one_or_none():
            raise ConflictError(f"Ya existe una motocicleta con la placa '{data.license_plate}'")

        motorcycle = Motorcycle(**data.model_dump())
        self.session.add(motorcycle)
        await self.session.commit()
        await self.session.refresh(motorcycle)
        return motorcycle

    async def get_by_id(self, motorcycle_id: int) -> Motorcycle:
        result = await self.session.execute(select(Motorcycle).where(Motorcycle.id == motorcycle_id))
        motorcycle = result.scalar_one_or_none()
        if not motorcycle:
            raise NotFoundError(f"Motocicleta con id {motorcycle_id} no encontrada")
        return motorcycle

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Motorcycle]:
        result = await self.session.execute(select(Motorcycle).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def update(self, motorcycle_id: int, data: MotorcycleUpdate) -> Motorcycle:
        motorcycle = await self.get_by_id(motorcycle_id)

        update_data = data.model_dump(exclude_unset=True)
        if "license_plate" in update_data:
            existing = await self.session.execute(
                select(Motorcycle).where(
                    Motorcycle.license_plate == update_data["license_plate"],
                    Motorcycle.id != motorcycle_id,
                )
            )
            if existing.scalar_one_or_none():
                raise ConflictError(f"Ya existe una motocicleta con la placa '{update_data['license_plate']}'")

        for field, value in update_data.items():
            setattr(motorcycle, field, value)

        await self.session.commit()
        await self.session.refresh(motorcycle)
        return motorcycle

    async def delete(self, motorcycle_id: int) -> None:
        motorcycle = await self.get_by_id(motorcycle_id)
        await self.session.delete(motorcycle)
        await self.session.commit()