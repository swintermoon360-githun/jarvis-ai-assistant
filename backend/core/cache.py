"""
Redis Cache Manager.
"""
import json
from typing import Any, Optional
import redis.asyncio as aioredis
from core.config import settings

_redis: Optional[aioredis.Redis] = None


async def init_redis():
    global _redis
    _redis = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)


async def cache_get(key: str) -> Optional[Any]:
    if _redis is None:
        return None
    val = await _redis.get(key)
    return json.loads(val) if val else None


async def cache_set(key: str, value: Any, ttl: int = 3600):
    if _redis:
        await _redis.setex(key, ttl, json.dumps(value))


async def cache_delete(key: str):
    if _redis:
        await _redis.delete(key)


async def init_chroma_placeholder():
    """Placeholder - actual init in memory.py."""
    pass


from core.vector_store import init_chroma  # noqa
