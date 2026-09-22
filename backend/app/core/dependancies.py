from app.core.config import SECRET_KEY, ALGORITHM
from fastapi import Depends, HTTPException, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt, JWTError
from app.database.connection import get_supabase

security = HTTPBearer()

async def get_current_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")

    token = authorization.split(" ", 1)[1]
    supabase = await get_supabase()

    response = await supabase.auth.get_user(token)

    if not response.user:
        raise HTTPException(status_code=401, detail="Invalid token")

    return response.user