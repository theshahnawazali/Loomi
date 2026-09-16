from app.core.config import SECRET_KEY, ALGORITHM
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt, JWTError

security = HTTPBearer()

def get_current_user(
    credentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        token_type = payload.get("type")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Missing user ID"
            )

        if token_type != "access":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type"
            )

        return {
            "user_id": int(user_id)
        }

    except HTTPException:
        raise

    except JWTError as e:
        print("JWT ERROR:", repr(e))

        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    except (ValueError, TypeError) as e:
        print("USER ID ERROR:", repr(e))

        raise HTTPException(
            status_code=401,
            detail="Invalid user ID"
        )