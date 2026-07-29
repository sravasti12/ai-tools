from fastapi import APIRouter
from app.services.cache import redis_client
from app.services.retrieval import init_qdrant, qdrant_client

router = APIRouter()

@router.get("/health")
async def health_check():
    redis_ok = False
    qdrant_ok = False

    try:
        if redis_client is not None:
            await redis_client.ping()
            redis_ok = True
    except Exception:
        redis_ok = False

    try:
        if qdrant_client is None:
            init_qdrant()
        qdrant_client.get_collections()
        qdrant_ok = True
    except Exception:
        qdrant_ok = False

    status = "ok" if redis_ok and qdrant_ok else "degraded"
    return {"status": status, "redis": redis_ok, "qdrant": qdrant_ok}
