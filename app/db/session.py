from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
)
from sqlalchemy.orm import sessionmaker

from app.config import settings

engine = create_async_engine(
    settings.postgres_dsn,
    echo=False,
)

AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """Create database tables asynchronously using SQLAlchemy's async engine.

    This function is intentionally minimal and uses the project's declarative
    `Base` from `app.db.models` so it creates all defined models' tables.
    """
    # Import here to avoid any potential import cycles at module import time
    from app.db.models import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)