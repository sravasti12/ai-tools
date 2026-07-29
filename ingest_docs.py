import asyncio
import json
from pathlib import Path
from app.services.ingest import ingest_documents

BASE_DIR = Path(__file__).resolve().parent

async def main():
    source_path = BASE_DIR / "docs.json"

    if not source_path.exists():
        raise FileNotFoundError(f"{source_path} not found")

    with source_path.open("r", encoding="utf-8") as f:
        records = json.load(f)

    ids = await ingest_documents(records)
    print(f"Ingested {len(ids)} documents: {ids}")

if __name__ == "__main__":
    asyncio.run(main())