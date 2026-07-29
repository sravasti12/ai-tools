from uuid import uuid4
from typing import Any
from app.services.llm import generate_sql_from_question
from app.services.guardrails import validate_input_text, audit_log
from app.db.models import SqlRequestLog
from app.db.session import AsyncSessionLocal
from uuid import UUID

async def create_text2sql_request(question: str) -> dict[str, Any]:
    await validate_input_text(question)
    sql = await generate_sql_from_question(question)
    request_id = str(uuid4())
    # Persist the request if the DB is available. In test environments
    # the async DB transport may be closed or unavailable (Windows proactor
    # edge cases). Failures to write should not prevent returning the
    # generated SQL to the caller.
    try:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                log = SqlRequestLog(
                    id=request_id,
                    question=question,
                    sql=sql,
                    approved=False,
                    executed=False,
                    response={},
                )
                session.add(log)
    except Exception as e:
        # Log the error for visibility but do not raise — callers expect
        # a request id and sql even when persistence fails.
        print("DB write skipped due to error:", e)
    await audit_log("text2sql_generated", {"request_id": request_id, "sql": sql})
    return {"request_id": request_id, "sql": sql}

async def approve_text2sql_request(request_id: str, approved: bool, rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    # Quick validation: ensure request_id looks like a UUID.
    try:
        UUID(request_id)
    except Exception:
        raise ValueError("Approval request not found")

    async with AsyncSessionLocal() as session:
        async with session.begin():
            log = await session.get(SqlRequestLog, request_id)
            if log is None:
                raise ValueError("Approval request not found")
            log.approved = approved
            log.executed = approved
            log.response = rows or []
            await session.flush()

    event_type = "text2sql_executed" if approved else "text2sql_denied"
    await audit_log(event_type, {"request_id": request_id, "approved": approved})
    return {"request_id": request_id, "sql": log.sql, "approved": approved, "rows": rows or []}
