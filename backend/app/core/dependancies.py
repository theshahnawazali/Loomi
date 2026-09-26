from app.core.config import SECRET_KEY, ALGORITHM
from fastapi import Depends, HTTPException, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt, JWTError
from app.database.connection import get_supabase

security = HTTPBearer()

async def get_current_user(authorization: str = Header(...)):
    """
    Extracts the Bearer token from the Authorization header
    and returns the authenticated Supabase user.
    """
 # Check whether the Authorization header contains a Bearer token
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")

    # Extract the actual JWT token from the header
    token = authorization.split(" ", 1)[1]

    # Get the Supabase client
    supabase = await get_supabase()

    # Verify the token and get the associated user
    response = await supabase.auth.get_user(token)

    # Reject the request if the token is invalid
    if not response.user:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Return the authenticated user
    return response.user