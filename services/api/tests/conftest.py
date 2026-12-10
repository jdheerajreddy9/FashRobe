import uuid

import httpx
import pytest
from sqlalchemy import text

from app.db import engine
from app.main import app
from app.models import Item


@pytest.fixture
async def client():
    """API client against the real database (dev mode: one dev user). Skips if Postgres isn't running."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("select 1 from alembic_version"))
    except Exception:
        pytest.skip("Postgres with migrations not available (docker compose up -d postgres; alembic upgrade head)")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        yield c
    await engine.dispose()


@pytest.fixture
async def make_item(client):
    from app.config import get_settings
    from app.db import SessionLocal

    async def _make(category="shirt", slot="top") -> uuid.UUID:
        async with SessionLocal() as s:
            item = Item(user_id=uuid.UUID(get_settings().dev_user_id), category=category, slot=slot, colors=["navy"])
            s.add(item)
            await s.commit()
            return item.id

    return _make
