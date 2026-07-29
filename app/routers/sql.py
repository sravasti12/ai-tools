from fastapi import APIRouter, HTTPException
from app.schemas import SqlRequest, SqlApprovalRequest, SqlResponse
from app.config import settings
from app.services.text2sql import create_text2sql_request, approve_text2sql_request

router = APIRouter()

@router.post("/generate", response_model=SqlResponse)
async def generate_sql(request: SqlRequest):
    if not settings.allow_text2sql:
        raise HTTPException(status_code=403, detail="Text2SQL is disabled")

    result = await create_text2sql_request(request.question)
    return SqlResponse(sql=result["sql"], approved=False, warning="Requires human approval before execution")

@router.post("/approve", response_model=SqlResponse)
async def approve_sql(request: SqlApprovalRequest):
    try:
        result = await approve_text2sql_request(request.request_id, request.approved)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    if not result["approved"]:
        return SqlResponse(sql=result["sql"], approved=False, warning="SQL generation denied by approver")

    return SqlResponse(sql=result["sql"], approved=True, rows=result["rows"])
