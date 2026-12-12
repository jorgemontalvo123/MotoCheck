import pytest
from httpx import AsyncClient


class TestWebViews:
    @pytest.mark.asyncio
    async def test_index_page(self, client: AsyncClient):
        response = await client.get("/")
        assert response.status_code == 200
        assert "MotoCheck" in response.text
        assert "Gestiona el mantenimiento" in response.text
        assert "Registrar moto" in response.text
        assert "Ver motocicletas" in response.text

    @pytest.mark.asyncio
    async def test_motorcycles_list_page(self, client: AsyncClient):
        response = await client.get("/motos")
        assert response.status_code == 200
        assert "Motocicletas" in response.text
        assert "Registrar nueva" in response.text

    @pytest.mark.asyncio
    async def test_motorcycle_create_page(self, client: AsyncClient):
        response = await client.get("/motos/nueva")
        assert response.status_code == 200
        assert "Registrar motocicleta" in response.text

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "motocheck-api"