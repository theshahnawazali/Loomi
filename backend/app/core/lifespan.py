from contextlib import asynccontextmanager
from app.database.buckets import ensure_buckets
from app.database.connection import redis_manager
from app.database.connection import get_supabase
from app.core.logger import get_logger


from contextlib import asynccontextmanager
from fastapi import FastAPI

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = None

    try:
        # 1. Initialize Supabase Storage
        logger.info("Checking Supabase Storage buckets...")
        await ensure_buckets()
        logger.info("Supabase Storage initialized.")

        # 2. Test Supabase database connection
        logger.info("Checking Supabase database connection...")
        db = await get_supabase()
        result = await db.rpc("health_check").execute()
        logger.info("Supabase database connected.")

        # 3. Initialize Redis
        logger.info("Connecting to Redis...")
        redis = await redis_manager.get_client()
        app.state.redis = redis

        pong = await redis.ping()
        logger.info("Redis connection: %s", pong)

        logger.info("Application startup successful.")

        yield

    except Exception:
        logger.exception("Application startup or runtime failed.")
        raise

    finally:
        if redis is not None:
            try:
                await redis_manager.close()
                logger.info("Redis connection closed.")
            except Exception:
                logger.exception("Failed to close Redis connection.")
