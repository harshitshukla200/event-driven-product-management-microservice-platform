import os
import redis.asyncio as aioredis

REDIS_URI = os.getenv("REDIS_URI", "redis://redis:6379/0")
redis = aioredis.from_url(REDIS_URI, encoding="utf-8", decode_responses=True)

async def delete_product_cache(product_id: str):
    await redis.delete(f"product:{product_id}")
