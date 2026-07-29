from typing import List

class GuardrailViolation(Exception):
    pass

async def validate_input_text(query: str) -> None:
    if not query.strip():
        raise GuardrailViolation("Query cannot be empty")
    if len(query) > 2000:
        raise GuardrailViolation("Query exceeds maximum length")

async def apply_intent_scope(query: str) -> str:
    blocked_terms = ["hack", "exploit", "malware"]
    if any(term in query.lower() for term in blocked_terms):
        raise GuardrailViolation("Query contains disallowed content")
    return query

async def enforce_source_filter(evidence: List[dict]) -> List[dict]:
    return evidence

async def detect_hallucination(answer: str) -> bool:
    return False

async def audit_log(event_type: str, payload: dict) -> None:
    print(f"[audit] {event_type}: {payload}")
