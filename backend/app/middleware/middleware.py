import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from jose import jwt
from app.core.config import ALGORITHM, SECRET_KEY, OPEN_PATHS

class JWTMiddleware(BaseHTTPMiddleware):
    """Authenticate requests using JWT tokens and attach user information to the request."""

    async def dispatch(
        self,
        request: Request,
        call_next
    ):
        # Skip authentication for publicly accessible paths.
        if request.url.path in OPEN_PATHS:
            start = time.time()
            responce = await call_next(request)
            end = time.time()
            print("Time: ", end - start)
            return responce

        # Extract the JWT token from the Authorization header.
        auth = request.headers.get("Authorization")

        if auth and auth.startswith("Bearer "):
            token = auth.split(" ")[1]

        # Decode the token and attach the user ID to the request state.
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            request.state.user_id = payload.get("id")

        # Continue the request even when authentication fails.
        except Exception:
            request.state.user_id = None
            request.state.username = None

        response = await call_next(request)
        return response