from app.db.models import Base
from app.db.session import engine

async def create_all_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)