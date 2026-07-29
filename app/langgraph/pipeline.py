from langgraph import StateGraph, START, END
from app.services.retrieval import (
    semantic_search,
    hybrid_search,
    rerank_candidates,
    hyde_augmented_search,
    crag_retrieval,
    self_rag_retrieval,
)
from app.services.guardrails import validate_input_text, apply_intent_scope, enforce_source_filter
from app.services.llm import create_embeddings

pipeline: StateGraph | None = None

def build_pipeline() -> StateGraph:
    global pipeline
    if pipeline is not None:
        return pipeline
    pipeline = StateGraph(name="enterprise-rag-k8s")
    # Add the same logical steps as before; StateGraph preserves step handlers
    pipeline.add_step("validate_input", validate_input_text)
    pipeline.add_step("scope_guard", apply_intent_scope)
    pipeline.add_step("embed_query", create_embeddings)
    pipeline.add_step("semantic_search", semantic_search)
    pipeline.add_step("hybrid_search", hybrid_search)
    pipeline.add_step("hyde_search", hyde_augmented_search)
    pipeline.add_step("rerank", rerank_candidates)
    pipeline.add_step("crag", crag_retrieval)
    pipeline.add_step("self_rag", self_rag_retrieval)
    pipeline.add_step("source_filter", enforce_source_filter)

    # Compile the StateGraph into an executable graph per langgraph 0.3.1 API
    compiled = pipeline.compile()
    pipeline = compiled
    return pipeline
