import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from supabase import acreate_client
import redis.asyncio as redis

load_dotenv()

DATABASE_URL = os.getenv("SUPABASE_URL")
REDIS_HOST = os.getenv("REDIS_URL")

# Create the database engine.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_size=5,
    max_overflow=5,
    connect_args={
        "connect_timeout": 10,
        "sslmode": "require",
    },
)

# Configure the database sessions factory.
SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

async def get_supabase():
    """Create and return Supabase client."""
    supabase = await acreate_client(
        os.getenv("PROJECT_URL"),
        os.getenv("SUPABASE_KEY")
    )
    return supabase


redis_client = redis.from_url(
    REDIS_HOST,
    decode_responses=True
)

async def check_redis():
    await redis_client.set("message", "Redis Connection test successfull.")
    message = await redis_client.get("message")
    print(message)

    await redis_client.close()