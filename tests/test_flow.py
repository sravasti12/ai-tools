import pytest
from app.schemas import QueryRequest
from app.services.flow import run_rag_query

class DummyResponse:
    def __init__(self, value):
        self.value = value

@pytest.mark.asyncio
async def test_run_rag_query_invalid_query(monkeypatch):
    request = QueryRequest(query="   ", top_k=3)
    with pytest.raises(Exception):
        await run_rag_query(request)
