from datetime import date
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.maintenance import Maintenance
from app.models.motorcycle import Motorcycle
from app.schemas.maintenance import MaintenanceCreate, MaintenanceUpdate
from app.core.exceptions import NotFoundError, BusinessRuleError


class MaintenanceService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _get_last_km(self, motorcycle_id: int) -> int:
        result = await self.session.execute(
            select(func.coalesce(func.max(Maintenance.km), Motorcycle.initial_km))
            .select_from(Motorcycle)
            .outerjoin(Maintenance, Maintenance.motorcycle_id == Motorcycle.id)
            .where(Motorcycle.id == motorcycle_id)
        )
        return result.scalar_one()

    async def _validate_business_rules(self, motorcycle_id: int, km: int, maintenance_date: date) -> None:
        last_km = await self._get_last_km(motorcycle_id)
        if km < last_km:
            raise BusinessRuleError(
                f"El kilometraje {km} es inferior al último registrado ({last_km}) para esta motocicleta. "
                f"El nuevo mantenimiento debe tener kilometraje >= {last_km}. Se permite igual kilometraje si corresponde a otro servicio el mismo día."
            )

        today = date.today()
        if maintenance_date > today:
            raise BusinessRuleError(
                f"La fecha del mantenimiento ({maintenance_date}) no puede ser posterior a la fecha actual ({today})."
            )

    async def create(self, data: MaintenanceCreate) -> Maintenance:
        motorcycle_result = await self.session.execute(select(Motorcycle).where(Motorcycle.id == data.motorcycle_id))
        motorcycle = motorcycle_result.scalar_one_or_none()
        if not motorcycle:
            raise NotFoundError(f"Motocicleta con id {data.motorcycle_id} no encontrada")

        await self._validate_business_rules(data.motorcycle_id, data.km, data.date)

        maintenance = Maintenance(**data.model_dump())
        self.session.add(maintenance)
        await self.session.commit()
        await self.session.refresh(maintenance)
        return maintenance

    async def get_by_id(self, maintenance_id: int) -> Maintenance:
        result = await self.session.execute(select(Maintenance).where(Maintenance.id == maintenance_id))
        maintenance = result.scalar_one_or_none()
        if not maintenance:
            raise NotFoundError(f"Mantenimiento con id {maintenance_id} no encontrado")
        return maintenance

    async def get_by_motorcycle(self, motorcycle_id: int, skip: int = 0, limit: int = 100) -> list[Maintenance]:
        motorcycle_result = await self.session.execute(select(Motorcycle).where(Motorcycle.id == motorcycle_id))
        if not motorcycle_result.scalar_one_or_none():
            raise NotFoundError(f"Motocicleta con id {motorcycle_id} no encontrada")

        result = await self.session.execute(
            select(Maintenance)
            .where(Maintenance.motorcycle_id == motorcycle_id)
            .order_by(Maintenance.date.desc(), Maintenance.km.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Maintenance]:
        result = await self.session.execute(select(Maintenance).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def update(self, maintenance_id: int, data: MaintenanceUpdate) -> Maintenance:
        maintenance = await self.get_by_id(maintenance_id)

        update_data = data.model_dump(exclude_unset=True)
        new_km = update_data.get("km", maintenance.km)
        new_date = update_data.get("date", maintenance.date)

        await self._validate_business_rules(maintenance.motorcycle_id, new_km, new_date)

        for field, value in update_data.items():
            setattr(maintenance, field, value)

        await self.session.commit()
        await self.session.refresh(maintenance)
        return maintenance

    async def delete(self, maintenance_id: int) -> None:
        maintenance = await self.get_by_id(maintenance_id)
        await self.session.delete(maintenance)
        await self.session.commit()