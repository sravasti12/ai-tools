import logging
import redis.asyncio as redis
from app.config import settings

# Keep the same module-level client variable and function signatures
redis_client: redis.Redis | None = None
_logger = logging.getLogger(__name__)


async def init_cache() -> None:
    """Initialize the asyncio Redis client using redis.from_url.

    If Redis is not available at startup, log a warning and continue without
    raising so the application can start. The rest of the code already
    handles a `None` client by skipping cache calls.
    """
    global redis_client
    try:
        # decode_responses=True makes Redis return str instead of bytes
        redis_client = redis.from_url(settings.redis_url, encoding="utf-8", decode_responses=True)
        await redis_client.ping()
        _logger.info("Connected to Redis at %s", settings.redis_url)
    except Exception as exc:  # catch connection and other redis errors
        _logger.warning("Could not connect to Redis at %s: %s", settings.redis_url, exc)
        redis_client = None

async def get_cached_response(key: str) -> str | None:
    if redis_client is None:
        return None
    return await redis_client.get(key)

async def set_cached_response(key: str, value: str, ttl: int = 300) -> None:
    if redis_client is None:
        return
    # redis-py uses `ex` for expire seconds
    await redis_client.set(key, value, ex=ttl)
