from typing import Any, List
from qdrant_client import QdrantClient
from app.config import settings
from app.services.llm import create_embeddings, generate_hyde_document

COLLECTION_NAME = "k8s_docs"
EMBEDDING_DIMENSION = 3072
DISTANCE_METRIC = "Cosine"

qdrant_client: QdrantClient | None = None

def init_qdrant() -> None:
    global qdrant_client
    if qdrant_client is None:
        qdrant_client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)

async def embed_text(text: str) -> List[float]:
    return await create_embeddings(text)

def _payload_for_hit(hit: Any) -> dict[str, Any]:
    payload = getattr(hit, "payload", {}) or {}
    payload["id"] = getattr(hit, "id", payload.get("id"))
    payload["score"] = float(getattr(hit, "score", 0.0))
    return payload

async def semantic_search(query_vector: List[float], top_k: int = 5) -> List[dict[str, Any]]:
    if qdrant_client is None:
        init_qdrant()
    results = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k,
        with_payload=True,
    )
    return [_payload_for_hit(hit) for hit in results]

async def sparse_search(query: str, top_k: int = 5) -> List[dict[str, Any]]:
    if qdrant_client is None:
        init_qdrant()
    query_vector = await create_embeddings(query)
    results = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k,
        with_payload=True,
    )
    return [_payload_for_hit(hit) for hit in results]

async def hybrid_search(query: str, query_vector: List[float], top_k: int = 5) -> List[dict[str, Any]]:
    semantic_docs = await semantic_search(query_vector, top_k=top_k)
    lexical_docs = await sparse_search(query, top_k=top_k)
    combined: dict[str, dict[str, Any]] = {doc["id"]:
                                           {**doc, "score": doc.get("score", 0.0)} for doc in semantic_docs}

    for doc in lexical_docs:
        if doc["id"] in combined:
            combined[doc["id"]]["score"] = max(combined[doc["id"]]["score"], doc.get("score", 0.0))
        else:
            combined[doc["id"]] = doc

    return sorted(combined.values(), key=lambda item: item.get("score", 0.0), reverse=True)[:top_k]

async def rerank_candidates(query: str, candidates: List[dict[str, Any]]) -> List[dict[str, Any]]:
    return sorted(candidates, key=lambda item: item.get("score", 0.0), reverse=True)

async def hyde_augmented_search(query: str, top_k: int = 5) -> List[dict[str, Any]]:
    pseudo_doc = await generate_hyde_document(query)
    vector = await create_embeddings(pseudo_doc)
    return await semantic_search(vector, top_k=top_k)

async def crag_retrieval(query: str, candidates: List[dict[str, Any]], top_k: int = 5) -> List[dict[str, Any]]:
    extra_prompts = [
        f"{query} troubleshooting steps",
        f"{query} manifest and config details",
    ]
    candidate_map = {doc["id"]: doc for doc in candidates}
    for prompt in extra_prompts:
        vector = await create_embeddings(prompt)
        results = await semantic_search(vector, top_k=top_k)
        for doc in results:
            existing = candidate_map.get(doc["id"])
            if existing:
                existing["score"] = max(existing["score"], doc.get("score", 0.0))
            else:
                candidate_map[doc["id"]] = doc
    return sorted(candidate_map.values(), key=lambda item: item.get("score", 0.0), reverse=True)[:top_k]

async def self_rag_retrieval(query: str, top_k: int = 5) -> List[dict[str, Any]]:
    variations = [
        query,
        f"{query} kubernetes incident response",
        f"{query} pod recovery steps",
    ]
    combined: dict[str, dict[str, Any]] = {}
    for variation in variations:
        vector = await create_embeddings(variation)
        results = await semantic_search(vector, top_k=top_k)
        for doc in results:
            if doc["id"] in combined:
                combined[doc["id"]]["score"] = max(combined[doc["id"]]["score"], doc.get("score", 0.0))
            else:
                combined[doc["id"]] = doc
    return sorted(combined.values(), key=lambda item: item.get("score", 0.0), reverse=True)[:top_k]
