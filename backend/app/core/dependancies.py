import httpx
from fastapi import HTTPException, Header, status
from supabase_auth.errors import AuthApiError
from app.database.connection import get_supabase
from app.service.storage import StorageService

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

        if not response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid token",
            )
    
        return {
            "user": response.user,
            "access_token": token,
        }
    
    except AuthApiError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )
    except (httpx.RemoteProtocolError, httpx.ReadTimeout,
            httpx.ConnectError) as e:
        print(f"Supabase connection error: {repr(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase Auth temporarily unavailable. Please retry."
        )

    except Exception as e:
        print(f"Authentication error: {repr(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token"
        )

async def get_storage() -> StorageService: # type: ignore
    return await StorageService.create()
