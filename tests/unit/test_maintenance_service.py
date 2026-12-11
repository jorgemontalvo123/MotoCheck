import pytest
from datetime import date, timedelta
from pydantic import ValidationError

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.schemas.maintenance import MaintenanceCreate, MaintenanceUpdate
from app.schemas.motorcycle import MotorcycleCreate
from app.services.maintenance_service import MaintenanceService
from app.services.motorcycle_service import MotorcycleService


class TestMaintenanceServiceBusinessRules:
    @pytest.mark.asyncio
    async def test_create_maintenance_valid_km_greater_than_last(self, maintenance_service: MaintenanceService, sample_motorcycle):
        data = MaintenanceCreate(
            motorcycle_id=sample_motorcycle.id,
            service_type="Oil change",
            date=date(2024, 1, 15),
            km=5000,
            description="First service",
        )
        maintenance = await maintenance_service.create(data)
        assert maintenance.km == 5000
        assert maintenance.motorcycle_id == sample_motorcycle.id

    @pytest.mark.asyncio
    async def test_create_maintenance_valid_km_equal_to_last_allowed(self, maintenance_service: MaintenanceService, sample_motorcycle):
        data = MaintenanceCreate(
            motorcycle_id=sample_motorcycle.id,
            service_type="Oil change",
            date=date(2024, 1, 15),
            km=1000,
            description="Same km another service",
        )
        maintenance = await maintenance_service.create(data)
        assert maintenance.km == 1000

    @pytest.mark.asyncio
    async def test_create_maintenance_invalid_km_less_than_last_rejected(self, maintenance_service: MaintenanceService, sample_maintenance):
        data = MaintenanceCreate(
            motorcycle_id=sample_maintenance.motorcycle_id,
            service_type="Brake check",
            date=date(2024, 2, 1),
            km=4000,
            description="Should fail - km less than last",
        )
        with pytest.raises(BusinessRuleError) as exc_info:
            await maintenance_service.create(data)
        assert "inferior al último registrado" in str(exc_info.value)
        assert "5000" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_maintenance_invalid_future_date_rejected(self, maintenance_service: MaintenanceService, sample_motorcycle):
        tomorrow = date.today() + timedelta(days=1)
        with pytest.raises(ValidationError):
            MaintenanceCreate(
                motorcycle_id=sample_motorcycle.id,
                service_type="Oil change",
                date=tomorrow,
                km=2000,
                description="Future date",
            )

    @pytest.mark.asyncio
    async def test_create_maintenance_valid_today_date_allowed(self, maintenance_service: MaintenanceService, sample_motorcycle):
        today = date.today()
        data = MaintenanceCreate(
            motorcycle_id=sample_motorcycle.id,
            service_type="Oil change",
            date=today,
            km=2000,
            description="Today's service",
        )
        maintenance = await maintenance_service.create(data)
        assert maintenance.date == today

    @pytest.mark.asyncio
    async def test_create_maintenance_motorcycle_not_found(self, maintenance_service: MaintenanceService):
        data = MaintenanceCreate(
            motorcycle_id=99999,
            service_type="Oil change",
            date=date(2024, 1, 15),
            km=5000,
        )
        with pytest.raises(NotFoundError) as exc_info:
            await maintenance_service.create(data)
        assert "no encontrada" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_update_maintenance_valid_km_increase(self, maintenance_service: MaintenanceService, sample_maintenance):
        data = MaintenanceUpdate(km=6000)
        updated = await maintenance_service.update(sample_maintenance.id, data)
        assert updated.km == 6000

    @pytest.mark.asyncio
    async def test_update_maintenance_invalid_km_decrease_rejected(self, maintenance_service: MaintenanceService, sample_maintenance):
        data = MaintenanceUpdate(km=4000)
        with pytest.raises(BusinessRuleError) as exc_info:
            await maintenance_service.update(sample_maintenance.id, data)
        assert "inferior al último registrado" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_update_maintenance_invalid_future_date_rejected(self, maintenance_service: MaintenanceService, sample_maintenance):
        tomorrow = date.today() + timedelta(days=1)
        with pytest.raises(ValidationError):
            MaintenanceUpdate(date=tomorrow)

    @pytest.mark.asyncio
    async def test_get_by_motorcycle_returns_ordered(self, maintenance_service: MaintenanceService, sample_motorcycle):
        await maintenance_service.create(MaintenanceCreate(
            motorcycle_id=sample_motorcycle.id,
            service_type="Service 1",
            date=date(2024, 1, 10),
            km=2000,
        ))
        await maintenance_service.create(MaintenanceCreate(
            motorcycle_id=sample_motorcycle.id,
            service_type="Service 2",
            date=date(2024, 1, 20),
            km=3000,
        ))

        maintenances = await maintenance_service.get_by_motorcycle(sample_motorcycle.id)
        assert len(maintenances) == 2  # sample_maintenance + 2 new = 3, but sample_maintenance may not be in this motorcycle
        assert maintenances[0].date >= maintenances[1].date

    @pytest.mark.asyncio
    async def test_delete_maintenance(self, maintenance_service: MaintenanceService, sample_maintenance):
        await maintenance_service.delete(sample_maintenance.id)
        with pytest.raises(NotFoundError):
            await maintenance_service.get_by_id(sample_maintenance.id)


class TestMaintenanceServiceEdgeCases:
    @pytest.mark.asyncio
    async def test_first_maintenance_uses_initial_km_as_baseline(self, maintenance_service: MaintenanceService, motorcycle_service: MotorcycleService):
        motorcycle = await motorcycle_service.create(MotorcycleCreate(
            brand="Yamaha",
            model="MT-07",
            year=2023,
            license_plate="XYZ-789",
            initial_km=5000,
        ))

        data = MaintenanceCreate(
            motorcycle_id=motorcycle.id,
            service_type="First service",
            date=date(2024, 1, 15),
            km=5000,
        )
        maintenance = await maintenance_service.create(data)
        assert maintenance.km == 5000

    @pytest.mark.asyncio
    async def test_first_maintenance_km_greater_than_initial(self, maintenance_service: MaintenanceService, motorcycle_service: MotorcycleService):
        motorcycle = await motorcycle_service.create(MotorcycleCreate(
            brand="Yamaha",
            model="MT-07",
            year=2023,
            license_plate="XYZ-790",
            initial_km=5000,
        ))

        data = MaintenanceCreate(
            motorcycle_id=motorcycle.id,
            service_type="First service",
            date=date(2024, 1, 15),
            km=6000,
        )
        maintenance = await maintenance_service.create(data)
        assert maintenance.km == 6000

    @pytest.mark.asyncio
    async def test_first_maintenance_km_less_than_initial_rejected(self, maintenance_service: MaintenanceService, motorcycle_service: MotorcycleService):
        motorcycle = await motorcycle_service.create(MotorcycleCreate(
            brand="Yamaha",
            model="MT-07",
            year=2023,
            license_plate="XYZ-791",
            initial_km=5000,
        ))

        data = MaintenanceCreate(
            motorcycle_id=motorcycle.id,
            service_type="First service",
            date=date(2024, 1, 15),
            km=4000,
        )
        with pytest.raises(BusinessRuleError) as exc_info:
            await maintenance_service.create(data)
        assert "inferior al último registrado" in str(exc_info.value)
        assert "5000" in str(exc_info.value)