from fastapi import APIRouter
from app.schemas import QueryRequest, QueryResponse
from app.services.flow import run_rag_query

router = APIRouter()

@router.post("/", response_model=QueryResponse)
async def run_query(request: QueryRequest):
    return await run_rag_query(request)
