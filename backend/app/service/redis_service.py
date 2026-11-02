import json
import redis.asyncio as redis
from app.database.connection import redis_client

CACHE_TTL = 300  # 5 minutes

class RedisService:
    def __init__(self):
        self.redis: redis.Redis = redis_client

    async def key_exit(
        self,
        key : str
    ):
        return await self.redis.exists(key)

    async def set_project(
        self,
        user_id : str,
        value : dict = [],
        ex : int = 300
    ):
        key = f"project:{user_id}"

        await self.redis.set(key,json.dumps(value),ex=ex)
        
    async def get_project(
        self,
        user_id : str,
    ):
        key = f"project:{user_id}"

        async with redis_client.pipeline(transaction=True) as pipe:
            pipe.get(key)
            pipe.expire(key, CACHE_TTL)
            data, _ = await pipe.execute()

        if data is None:
            return None

        return json.loads(data)


    async def delete(self, key: str):
        await self.redis.delete(key)