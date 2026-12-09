"""Dev helper: create tables directly. Replace with Alembic migrations in milestone 1.

uv run python -m app.create_tables
"""

import asyncio

from sqlalchemy import text

from app import models  # noqa: F401  (registers tables)
from app.config import get_settings
from app.db import Base, engine


async def main() -> None:
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
        user_id = get_settings().dev_user_id
        await conn.execute(
            text("INSERT INTO users (id, currency, style_prefs) VALUES (:id, 'USD', '{}') ON CONFLICT DO NOTHING"),
            {"id": user_id},
        )
    print("Tables ready.")


if __name__ == "__main__":
    asyncio.run(main())
