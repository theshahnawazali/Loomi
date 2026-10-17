
from fastapi import HTTPException, Header
from supabase_auth.errors import AuthApiError
from app.database.connection import get_supabase

async def get_current_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header",
        )

    token = authorization.split(" ", 1)[1].strip()

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Access token missing",
        )

    supabase = await get_supabase()

    try:
        response = await supabase.auth.get_user(token)
    except AuthApiError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )

    if not response.user:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    return {
        "user": response.user,
        "access_token": token,
    }
