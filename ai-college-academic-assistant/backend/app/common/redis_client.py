import json
import time
from typing import Any
from .config import settings
from .logger import logger

_redis_pool = None
_memory_cache: dict[str, tuple[Any, float]] = {}


async def init_redis():
    global _redis_pool
    if not settings.REDIS_ENABLED:
        logger.info("redis_disabled_using_memory_cache")
        return
    try:
        import redis.asyncio as aioredis
        _redis_pool = aioredis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=20,
        )
        await _redis_pool.ping()
        logger.info("redis_connected")
    except Exception as e:
        logger.warning("redis_connect_failed_fallback_memory", error=str(e))
        _redis_pool = None


async def close_redis():
    global _redis_pool
    if _redis_pool:
        await _redis_pool.close()
        _redis_pool = None


async def cache_get(key: str) -> Any | None:
    if _redis_pool:
        try:
            val = await _redis_pool.get(key)
            if val:
                return json.loads(val)
            return None
        except Exception as e:
            logger.warning("redis_get_failed", key=key, error=str(e))
            return None
    entry = _memory_cache.get(key)
    if entry:
        val, expire_at = entry
        if time.time() < expire_at:
            return val
        _memory_cache.pop(key, None)
    return None


async def cache_set(key: str, value: Any, ttl: int | None = None):
    if _redis_pool:
        try:
            await _redis_pool.setex(key, ttl or settings.REDIS_RULE_TTL, json.dumps(value, ensure_ascii=False))
        except Exception as e:
            logger.warning("redis_set_failed", key=key, error=str(e))
    else:
        expire_at = time.time() + (ttl or settings.REDIS_RULE_TTL)
        _memory_cache[key] = (value, expire_at)


async def cache_delete(key: str):
    if _redis_pool:
        try:
            await _redis_pool.delete(key)
        except Exception as e:
            logger.warning("redis_delete_failed", key=key, error=str(e))
    else:
        _memory_cache.pop(key, None)


async def cache_delete_pattern(pattern: str):
    if _redis_pool:
        try:
            keys = await _redis_pool.keys(pattern)
            if keys:
                await _redis_pool.delete(*keys)
        except Exception as e:
            logger.warning("redis_delete_pattern_failed", pattern=pattern, error=str(e))
    else:
        prefix = pattern.rstrip("*")
        keys_to_delete = [k for k in _memory_cache if k.startswith(prefix)]
        for k in keys_to_delete:
            _memory_cache.pop(k, None)