import redis.asyncio as redis
from fastapi import FastAPI, Request
from app.models import *
from app.database.connection import engine
from app.database.base import Base
from app.exceptions.exception import AppExceptions
from app.exceptions.handler import input_filed_empty_handler
from app.routes import *
from contextlib import asynccontextmanager
from app.database.buckets import ensure_buckets
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import redis_client, get_supabase
from app.core.config import origins


from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Check Supabase Storage buckets
    await ensure_buckets()

    # 2. Test Supabase database connection
    db = await get_supabase()
    await db.rpc("health_check").execute()
    print("Supabase database connected")

    # 3. Test Redis connection
    app.state.redis = redis_client
    pong = await app.state.redis.ping()
    print(f"Redis connection: {pong}")

    yield
    # 4. Close Redis connection
    await app.state.redis.aclose()


# Initialize the FastAPI application with the lifespan handler.
app = FastAPI(lifespan=lifespan)



app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create all database tables defined in the SQLAlchemy models if they don't exist.
Base.metadata.create_all(engine)

# Register all application routers with the FastAPI app.
for router in routers:
    app.include_router(router)

# Attach the rate limiter to the FastAPI application state.
app.state.limiter = limiter

# Handle rate limit violations by returning a 429 Too Many Requests response.
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


app.add_exception_handler(
    AppExceptions,
    input_filed_empty_handler,
)

@app.get("/health")
@limiter.limit("5/minutes")
async def health(
    request : Request
):
    return {
        "status" : True
    }

@app.get("/")
@limiter.limit("5/minutes")
def root(
    request : Request
):
    return {
        "status" : True
    }