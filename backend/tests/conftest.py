import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app   # apna FastAPI app jahan se import hota hai, wahi path daalna

@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac