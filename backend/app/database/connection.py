import os
import asyncio
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from supabase import acreate_client, AsyncClient
import redis.asyncio as redis

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.database_url = os.getenv("SUPABASE_URL")

        if not self.database_url:
            raise RuntimeError("SUPABASE_URL must be configured")

        self.engine = create_engine(
            self.database_url,
            pool_pre_ping=True,
            pool_recycle=1800,
            pool_size=5,
            max_overflow=5,
            connect_args={
                "connect_timeout": 10,
                "sslmode": "require",
            },
        )

        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False
        )

    def get_session(self):
        """Return a new database session."""
        return self.SessionLocal()

    def close(self):
        """Dispose database engine."""
        self.engine.dispose()


class SupabaseManager:
    def __init__(self):
        self.project_url = os.getenv("PROJECT_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")

        self._client = None
        self._new_client = None
        self._lock = asyncio.Lock()

    async def _create_client(self):
        return await acreate_client(
            self.project_url,
            self.supabase_key
        )

    async def create_worker_client(self):
        return await acreate_client(
            supabase_url=self.project_url,
            supabase_key=self.supabase_key
        )

    async def close_worker_client(
        self,
        client : AsyncClient
    ):
        """Release the HTTP connections of a client."""
        session = getattr(client.storage, "session", None)
        if session is not None:
            await session.aclose()


    async def get_client(self):
        """Return a shared Supabase client."""
        if self._client is None:
            async with self._lock:
                if self._client is None:
                    self._client = await self._create_client()

        return self._client

    async def get_client_for_token(self, access_token: str):
        """Create an isolated client for user authentication."""
        client = await self._create_client()

        client.options.headers["Authorization"] = (
            f"Bearer {access_token}"
        )

        return client


class RedisManager:
    """Manage Redis connection and operations."""

    def __init__(self):
        redis_url = os.getenv("REDIS_URL")

        if not redis_url:
            raise RuntimeError("REDIS_URL must be configured")

        self.client = redis.from_url(
            redis_url,
            decode_responses=True,
        )

    async def get_client(self):
        return self.client

    async def check_connection(self):
        """Check Redis connectivity."""
        await self.client.set(
            "message",
            "Redis connection test successful."
        )

        message = await self.client.get("message")
        print(message)

        return message

    async def close(self):
        await self.client.aclose()


# Application-level instances

database = DatabaseManager()
supabase_manager = SupabaseManager()
redis_manager = RedisManager()


# Optional convenience functions

def get_db():
    return database.get_session()

def close_db():
    return database.close()

def get_engine():
    return database.engine

async def get_supabase():
    return await supabase_manager.get_client()

async def worker_client():
    return await supabase_manager.create_worker_client()

async def close_worker_client(client : AsyncClient):
    return await supabase_manager.close_worker_client(client=client)

async def get_supabase_for_token(access_token: str):
    return await supabase_manager.get_client_for_token(access_token)


async def check_redis():
    return await redis_manager.check_connection()
