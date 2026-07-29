from typing import List
from app.schemas import QueryRequest, QueryResponse
from app.config import settings
from app.services.cache import get_cached_response, set_cached_response
from app.services.guardrails import (
    validate_input_text,
    apply_intent_scope,
    enforce_source_filter,
    detect_hallucination,
    audit_log,
)
from app.services.llm import generate_text
from app.services.retrieval import (
    init_qdrant,
    embed_text,
    semantic_search,
    hybrid_search,
    rerank_candidates,
    hyde_augmented_search,
    crag_retrieval,
    self_rag_retrieval,
)


def build_prompt(query: str, evidence: List[dict[str, str]]) -> str:
    context_blocks = []
    for idx, doc in enumerate(evidence, start=1):
        source_text = doc.get("content", "")
        context_blocks.append(f"Source {idx}: {source_text}")

    context = "\n\n".join(context_blocks)
    return (
        "You are an enterprise assistant for Kubernetes IT operations. Answer only using the provided context, "
        "do not hallucinate, and cite the relevant sources when possible.\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{query}\n\nAnswer:"
    )


async def run_rag_query(request: QueryRequest) -> QueryResponse:
    await validate_input_text(request.query)
    query_text = await apply_intent_scope(request.query)

    cache_key = (
        f"query:{query_text}:{request.top_k}:{request.use_hybrid}:"
        f"{request.use_reranking}:{request.use_hyde}:{request.use_crag}:{request.use_self_rag}"
    )
    cached = await get_cached_response(cache_key)
    if cached:
        return QueryResponse(answer=cached, evidence=[], source_ids=[], cached=True)

    init_qdrant()
    query_vector = await embed_text(query_text)
    candidates = await semantic_search(query_vector, top_k=request.top_k)

    if request.use_hybrid:
        candidates = await hybrid_search(query_text, query_vector, top_k=request.top_k)

    if request.use_hyde:
        hyde_results = await hyde_augmented_search(query_text, top_k=request.top_k)
        candidate_map = {item["id"]: item for item in candidates}
        for doc in hyde_results:
            existing = candidate_map.get(doc["id"])
            if existing:
                existing["score"] = max(existing.get("score", 0.0), doc.get("score", 0.0))
            else:
                candidate_map[doc["id"]] = doc
        candidates = sorted(candidate_map.values(), key=lambda item: item.get("score", 0.0), reverse=True)[: request.top_k]

    if request.use_crag:
        candidates = await crag_retrieval(query_text, candidates, top_k=request.top_k)

    if request.use_self_rag:
        candidates = await self_rag_retrieval(query_text, top_k=request.top_k)

    if request.use_reranking:
        candidates = await rerank_candidates(query_text, candidates)

    filtered_candidates = await enforce_source_filter(candidates)
    prompt = build_prompt(query_text, filtered_candidates)
    answer = await generate_text(prompt, model=settings.llm_model, max_tokens=512)

    if await detect_hallucination(answer):
        answer = (
            "The result may be uncertain. Please verify with official Kubernetes runbooks and operational documentation."
        )

    evidence = [doc.get("content", "") for doc in filtered_candidates]
    source_ids = [doc.get("id", "unknown") for doc in filtered_candidates]

    await set_cached_response(cache_key, answer)
    await audit_log("query", {"query": query_text, "source_ids": source_ids, "cached": False})
    return QueryResponse(answer=answer, evidence=evidence, source_ids=source_ids, cached=False)
