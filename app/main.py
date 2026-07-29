from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.routers import query, sql
from app.services.cache import init_cache
from app.services.health import router as health_router
from app.db.session import init_db
#from app.langgraph.pipeline import build_pipeline

app = FastAPI(title="Enterprise RAG for Kubernetes IT Operations")

app.include_router(query.router, prefix="/api/query", tags=["query"])
app.include_router(sql.router, prefix="/api/sql", tags=["sql"])
app.include_router(health_router, prefix="/api", tags=["health"])

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_cache()
    await init_db()
    # build_pipeline()
    yield

app.router.lifespan_context = lifespan

@app.get("/")
async def read_root():
    return {
        "status": "ok",
        "message": "Enterprise RAG for Kubernetes IT Operations",
        "documentation": "/docs",
        "health": "/api/health"
    }
