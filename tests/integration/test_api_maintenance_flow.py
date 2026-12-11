import pytest
from datetime import date
from httpx import AsyncClient


class TestAPIMaintenanceFlow:
    @pytest.mark.asyncio
    async def test_full_motorcycle_maintenance_crud_flow(self, client: AsyncClient):
        # Create motorcycle
        motorcycle_data = {
            "brand": "Honda",
            "model": "CB500F",
            "year": 2022,
            "license_plate": "ABC-123",
            "initial_km": 1000,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        assert response.status_code == 201
        motorcycle = response.json()
        motorcycle_id = motorcycle["id"]
        assert motorcycle["license_plate"] == "ABC-123"

        # Create first maintenance
        maintenance_data = {
            "motorcycle_id": motorcycle_id,
            "service_type": "Oil change",
            "date": "2024-01-15",
            "km": 5000,
            "description": "First service",
        }
        response = await client.post("/maintenances", json=maintenance_data)
        assert response.status_code == 201
        maintenance1 = response.json()
        assert maintenance1["km"] == 5000
        assert maintenance1["motorcycle_id"] == motorcycle_id

        # Create second maintenance with higher km
        maintenance_data2 = {
            "motorcycle_id": motorcycle_id,
            "service_type": "Brake check",
            "date": "2024-02-15",
            "km": 6000,
        }
        response = await client.post("/maintenances", json=maintenance_data2)
        assert response.status_code == 201
        maintenance2 = response.json()
        assert maintenance2["km"] == 6000

        # Create third maintenance with same km (allowed - another service same day)
        maintenance_data3 = {
            "motorcycle_id": motorcycle_id,
            "service_type": "Filter change",
            "date": "2024-02-15",
            "km": 6000,
        }
        response = await client.post("/maintenances", json=maintenance_data3)
        assert response.status_code == 201
        maintenance3 = response.json()
        assert maintenance3["km"] == 6000

        # List maintenances for motorcycle
        response = await client.get(f"/maintenances/motorcycle/{motorcycle_id}")
        assert response.status_code == 200
        maintenances = response.json()
        assert len(maintenances) == 3
        # Should be ordered by date desc, km desc
        assert maintenances[0]["km"] == 6000
        assert maintenances[1]["km"] == 6000
        assert maintenances[2]["km"] == 5000

    @pytest.mark.asyncio
    async def test_reject_maintenance_km_less_than_last(self, client: AsyncClient):
        # Create motorcycle
        motorcycle_data = {
            "brand": "Yamaha",
            "model": "MT-07",
            "year": 2023,
            "license_plate": "XYZ-789",
            "initial_km": 1000,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        assert response.status_code == 201
        motorcycle = response.json()

        # Create first maintenance
        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": "2024-01-15",
            "km": 5000,
        })
        assert response.status_code == 201

        # Try to create maintenance with lower km - should fail
        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Brake check",
            "date": "2024-02-01",
            "km": 4000,
        })
        assert response.status_code == 400
        assert "inferior al último registrado" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_reject_maintenance_future_date(self, client: AsyncClient):
        from datetime import date, timedelta
        tomorrow = (date.today() + timedelta(days=1)).isoformat()

        motorcycle_data = {
            "brand": "Kawasaki",
            "model": "Ninja 400",
            "year": 2022,
            "license_plate": "KAW-001",
            "initial_km": 0,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        assert response.status_code == 201
        motorcycle = response.json()

        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": tomorrow,
            "km": 1000,
        })
        # Falla en validación de schema (Pydantic) -> 422
        assert response.status_code == 422
        detail = response.json()["detail"]
        assert any("no puede ser posterior a la fecha actual" in str(err) for err in detail)

    @pytest.mark.asyncio
    async def test_accept_maintenance_today_date(self, client: AsyncClient):
        today = date.today().isoformat()

        motorcycle_data = {
            "brand": "Suzuki",
            "model": "GSX-R750",
            "year": 2021,
            "license_plate": "SUZ-001",
            "initial_km": 0,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        assert response.status_code == 201
        motorcycle = response.json()

        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": today,
            "km": 1000,
        })
        assert response.status_code == 201
        assert response.json()["date"] == today

    @pytest.mark.asyncio
    async def test_update_maintenance_km_increase(self, client: AsyncClient):
        motorcycle_data = {
            "brand": "Ducati",
            "model": "Monster 797",
            "year": 2020,
            "license_plate": "DUC-001",
            "initial_km": 2000,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        motorcycle = response.json()

        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": "2024-01-15",
            "km": 5000,
        })
        maintenance = response.json()

        # Update km to higher value
        response = await client.patch(f"/maintenances/{maintenance['id']}", json={"km": 7000})
        assert response.status_code == 200
        assert response.json()["km"] == 7000

    @pytest.mark.asyncio
    async def test_reject_update_maintenance_km_decrease(self, client: AsyncClient):
        motorcycle_data = {
            "brand": "BMW",
            "model": "F 900 R",
            "year": 2022,
            "license_plate": "BMW-001",
            "initial_km": 1000,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        motorcycle = response.json()

        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": "2024-01-15",
            "km": 5000,
        })
        maintenance = response.json()

        # Try to decrease km
        response = await client.patch(f"/maintenances/{maintenance['id']}", json={"km": 4000})
        assert response.status_code == 400
        assert "inferior al último registrado" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_delete_maintenance(self, client: AsyncClient):
        motorcycle_data = {
            "brand": "KTM",
            "model": "Duke 390",
            "year": 2023,
            "license_plate": "KTM-001",
            "initial_km": 0,
        }
        response = await client.post("/motorcycles", json=motorcycle_data)
        motorcycle = response.json()

        response = await client.post("/maintenances", json={
            "motorcycle_id": motorcycle["id"],
            "service_type": "Oil change",
            "date": "2024-01-15",
            "km": 1000,
        })
        maintenance = response.json()

        response = await client.delete(f"/maintenances/{maintenance['id']}")
        assert response.status_code == 204

        response = await client.get(f"/maintenances/{maintenance['id']}")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "motocheck-api"