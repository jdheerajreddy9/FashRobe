"""Background jobs (arq on Redis). Run with:  uv run arq app.worker.WorkerSettings"""

import uuid

from arq.connections import RedisSettings
from arq.cron import cron

from app import storage
from app.ai.segment import segment
from app.ai.tagger import tag
from app.config import get_settings
from app.db import SessionLocal
from app.models import Item, Scan


async def process_scan(ctx: dict, scan_id: str) -> int:
    """Photo -> garment cut-outs -> tags + embedding -> catalogue items."""
    async with SessionLocal() as session:
        scan = await session.get(Scan, uuid.UUID(scan_id))
        if scan is None:
            return 0
        try:
            image = storage.get_bytes(scan.image_key)
            garments = await segment(image)
            for g in garments:
                item_id = uuid.uuid4()
                cutout_key = f"cutouts/{scan.user_id}/{item_id}.png"
                storage.put_bytes(cutout_key, g.png)
                t = tag(g.png, hint=g.label)
                session.add(
                    Item(
                        id=item_id,
                        user_id=scan.user_id,
                        scan_id=scan.id,
                        category=t.category,
                        slot=t.slot,
                        colors=t.colors,
                        pattern=t.pattern,
                        material=t.material,
                        cutout_key=cutout_key,
                        embedding=t.embedding,
                    )
                )
            scan.status = "done"
            await session.commit()
            return len(garments)
        except Exception as exc:  # keep the scan visible as failed
            await session.rollback()
            scan.status, scan.error = "failed", str(exc)[:500]
            await session.commit()
            raise


async def refresh_prices(ctx: dict) -> None:
    """Milestone 6: pull current prices for watched products from deal sources."""


async def startup(ctx: dict) -> None:
    storage.ensure_bucket()


class WorkerSettings:
    functions = [process_scan]
    on_startup = startup
    cron_jobs = [cron(refresh_prices, hour={0, 6, 12, 18}, minute=0)]
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
