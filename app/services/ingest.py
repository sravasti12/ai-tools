import asyncio
from uuid import uuid4
from typing import Any

from qdrant_client.http.models import Distance, VectorParams

import app.services.retrieval as retrieval
from app.services.llm import create_embeddings
from app.db.models import Document
from app.db.session import AsyncSessionLocal


def _collection_name(collection: Any) -> str | None:
    if isinstance(collection, dict):
        return collection.get("name")
    return getattr(collection, "name", None)


def _get_vectors_config(collection: Any) -> tuple[int | None, str | None]:
    vectors = None
    if isinstance(collection, dict):
        vectors = collection.get("vectors_config") or collection.get("vectors")
    else:
        vectors = getattr(collection, "vectors_config", None) or getattr(collection, "vectors", None)

    if vectors is None:
        return None, None

    if isinstance(vectors, dict):
        default = vectors.get("default") if "default" in vectors else vectors
        if isinstance(default, dict):
            size = default.get("size")
            distance = default.get("distance")
            return size, distance

        size = getattr(default, "size", None)
        distance = getattr(default, "distance", None)
        return size, distance

    return None, None


def _create_collection() -> None:
    retrieval.qdrant_client.create_collection(
        collection_name=retrieval.COLLECTION_NAME,
        vectors_config=VectorParams(
            size=retrieval.EMBEDDING_DIMENSION,
            distance=Distance.COSINE,
        ),
    )


async def ensure_collection():
    # Initialize Qdrant client if it hasn't been created yet
    if retrieval.qdrant_client is None:
        retrieval.init_qdrant()

    collections = retrieval.qdrant_client.get_collections().collections
    existing = next(
        (c for c in collections if _collection_name(c) == retrieval.COLLECTION_NAME),
        None,
    )

    if existing is None:
        _create_collection()
        return

    size, _ = _get_vectors_config(existing)
    if size != retrieval.EMBEDDING_DIMENSION:
        retrieval.qdrant_client.delete_collection(collection_name=retrieval.COLLECTION_NAME)
        _create_collection()


async def ingest_documents(records: list[dict[str, Any]]) -> list[str]:
    await ensure_collection()

    document_ids: list[str] = []

    async with AsyncSessionLocal() as db:
        async with db.begin():
            for record in records:
                doc_id = str(uuid4())

                document = Document(
                    id=doc_id,
                    title=record["title"],
                    source=record.get("source", "k8s-docs"),
                    content=record["content"],
                    doc_metadata=record.get("metadata", {}),
                )

                db.add(document)
                document_ids.append(doc_id)

    upsert_points = []

    for doc_id, record in zip(document_ids, records):
        vector = await create_embeddings(record["content"])

        upsert_points.append(
            {
                "id": doc_id,
                "vector": vector,
                "payload": {
                    "title": record["title"],
                    "source": record.get("source", "k8s-docs"),
                    "content": record["content"],
                    "metadata": record.get("metadata", {}),
                },
            }
        )

    loop = asyncio.get_running_loop()

    await loop.run_in_executor(
        None,
        retrieval.qdrant_client.upsert,
        retrieval.COLLECTION_NAME,
        upsert_points,
    )

    return document_ids