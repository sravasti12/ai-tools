from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    use_hybrid: bool = True
    use_reranking: bool = True
    use_hyde: bool = True
    use_crag: bool = False
    use_self_rag: bool = False

class QueryResponse(BaseModel):
    answer: str
    evidence: List[str]
    source_ids: List[str]
    cached: bool = False

class SqlRequest(BaseModel):
    question: str
    approve_sql: bool = False

class SqlApprovalRequest(BaseModel):
    request_id: str
    approved: bool

class SqlResponse(BaseModel):
    sql: Optional[str]
    approved: bool
    rows: Optional[List[dict]] = None
    warning: Optional[str] = None
