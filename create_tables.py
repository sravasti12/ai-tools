import asyncio

from app.db.init_models import create_all_tables

async def main():
    await create_all_tables()
    print("Tables created successfully!")

if __name__ == "__main__":
    asyncio.run(main())