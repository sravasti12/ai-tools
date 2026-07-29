# Enterprise RAG for Kubernetes IT Operations

This repository contains the backend service for an enterprise RAG (retrieval-augmented generation) system targeting Kubernetes IT operations. It provides query, SQL generation, and health endpoints, with support for vector search, LLM integration, and async SQLAlchemy persistence.

## Features

- FastAPI backend with `/api/query`, `/api/sql`, and `/api/health`
- Async SQLAlchemy PostgreSQL persistence
- Qdrant-based vector retrieval support
- Redis caching via `redis.asyncio`
- LangGraph pipeline integration
- Safe fallback for SQL generation when LLM endpoints fail

## Requirements

- Python 3.11
- PostgreSQL (for production DB)
- Redis (optional)
- Qdrant (optional)

## Setup

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy environment variables:

```bash
copy .env.example .env
```

4. Update `.env` values as needed.

## Run

```bash
uvicorn app.main:app --reload
```

Then open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/docs`

## Tests

```bash
python -m pytest -q
```

## Notes

- The app now uses a FastAPI lifespan handler for startup initialization.
- The SQL generation flow includes a fallback SQL response if the LLM request fails.
- The root endpoint returns a basic status payload at `/`.
