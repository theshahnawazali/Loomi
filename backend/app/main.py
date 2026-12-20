import redis.asyncio as redis
from fastapi import FastAPI, Request
from app.models import *
from app.database.connection import get_engine
from app.database.base import Base
from app.exceptions.exception import AppExceptions
from app.exceptions.handler import input_filed_empty_handler
from app.routes import *
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import origins
from app.core.lifespan import lifespan


from fastapi import FastAPI

# Initialize the FastAPI application with the lifespan handler.
app = FastAPI(lifespan=lifespan)


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://loomi-ml.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create all database tables defined in the SQLAlchemy models if they don't exist.
engine = get_engine()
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
async def health(
    request : Request
):
    return {
        "status" : "OK"
    }

@app.get("/")
@limiter.limit("5/minutes")
def root(
    request : Request
):
    return {
        "status" : True
    }
