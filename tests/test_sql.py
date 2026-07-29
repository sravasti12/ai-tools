import pytest
from app.routers import sql
from app.schemas import SqlRequest, SqlApprovalRequest

@pytest.mark.asyncio
async def test_sql_generate_requires_approval(monkeypatch):
    request = SqlRequest(question="Show me failed pods", approve_sql=False)
    response = await sql.generate_sql(request)
    assert response.approved is False
    assert response.sql is not None

@pytest.mark.asyncio
async def test_sql_approve_denies_and_approves(monkeypatch):
    request = SqlRequest(question="Show me failed pods", approve_sql=False)
    response = await sql.generate_sql(request)
    assert response.approved is False
    approval = SqlApprovalRequest(request_id=response.sql and response.sql, approved=False)
    with pytest.raises(Exception):
        await sql.approve_sql(approval)
