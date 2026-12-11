"""Small Redis wrapper with an in-process fallback, shared by the Minecraft API and services.

Redis is reached through the application runtime (set up in core.lifespan). When it is
unavailable (unit tests, Redis outage) values live in an in-memory dict with expiry.
"""
import logging
import time
from typing import Optional

logger = logging.getLogger("services.mc_cache")

_fallback_cache: dict[str, tuple[str, float]] = {}


def _redis():
    # Imported lazily: core.lifespan imports plugins, which import services.
    from core.lifespan import runtime

    return runtime.redis


async def cache_set(key: str, value: str, ex: int = 300) -> None:
    _fallback_cache[key] = (value, time.time() + ex)
    redis = _redis()
    if redis:
        try:
            await redis.set(key, value, ex=ex)
        except Exception as exc:
            logger.warning(f"Redis set failed for {key}: {exc}")


async def cache_set_nx(key: str, value: str, ex: int = 30) -> bool:
    redis = _redis()
    if redis:
        try:
            acquired = await redis.set(key, value, ex=ex, nx=True)
            if acquired:
                _fallback_cache[key] = (value, time.time() + ex)
            return bool(acquired)
        except Exception as exc:
            logger.warning(f"Redis set nx failed for {key}: {exc}")
    now = time.time()
    entry = _fallback_cache.get(key)
    if entry and now <= entry[1]:
        return False
    _fallback_cache[key] = (value, now + ex)
    return True


async def cache_get(key: str) -> Optional[str]:
    redis = _redis()
    if redis:
        try:
            val = await redis.get(key)
            if isinstance(val, (str, bytes)):
                return val.decode() if isinstance(val, bytes) else val
        except Exception as exc:
            logger.warning(f"Redis get failed for {key}: {exc}")
    entry = _fallback_cache.get(key)
    if entry:
        val, expiry = entry
        if time.time() <= expiry:
            return val
        _fallback_cache.pop(key, None)
    return None


async def cache_delete(*keys: str) -> None:
    for k in keys:
        _fallback_cache.pop(k, None)
    redis = _redis()
    if redis:
        try:
            await redis.delete(*keys)
        except Exception as exc:
            logger.warning(f"Redis delete failed for {keys}: {exc}")
