from typing import List

async def score_retrieval(candidates: List[dict], query: str) -> float:
    if not candidates:
        return 0.0
    return sum(float(c.get("score", 0.0)) for c in candidates) / len(candidates)

async def evaluate_answer(answer: str, expected_keywords: List[str]) -> dict:
    score = sum(1 for keyword in expected_keywords if keyword.lower() in answer.lower())
    return {
        "keyword_coverage": score / max(len(expected_keywords), 1),
        "length": len(answer),
    }
