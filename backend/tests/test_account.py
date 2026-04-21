import pytest
from httpx import AsyncClient
from main import app


@pytest.mark.asyncio
async def test_get_addresses_unauthorized():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/account/addresses")
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_preferences_unauthorized():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.put("/api/account/preferences", json={
            "language": "es"
        })
        assert response.status_code == 401