from contextlib import asynccontextmanager

from arq import create_pool
from arq.connections import RedisSettings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import storage
from app.config import get_settings
from app.routers import avatar, deals, items, me, outfits, scans, stylist


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage.ensure_bucket()
    app.state.queue = await create_pool(RedisSettings.from_dsn(get_settings().redis_url))
    yield
    await app.state.queue.aclose()


app = FastAPI(title="FashRobe API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

for router in (me.router, avatar.router, outfits.router, items.router, scans.router, stylist.router, deals.router):
    app.include_router(router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
