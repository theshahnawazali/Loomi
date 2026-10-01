import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

@pytest.mark.asyncio
async def test_login_success(client):
    fake_responce = MagicMock()
    fake_responce.user.email = "test@example.com"

    mock_supabase = MagicMock()
    mock_supabase.auth.sign_in_with_password = AsyncMock(return_value=fake_responce)

    with patch("app.routes.auth.get_supabase",new=AsyncMock(return_value=mock_supabase)):
        res = await client.post("/login", json={
            "email": "test@example.com",
            "password": "password123"
        })

        assert res.status_code == 200