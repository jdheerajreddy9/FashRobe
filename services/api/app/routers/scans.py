import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import storage
from app.db import get_session
from app.deps import current_user_id
from app.models import Item, Scan
from app.schemas import ScanOut

router = APIRouter(prefix="/v1/scans", tags=["wardrobe"])


@router.post("", response_model=ScanOut)
async def create_scan(session: AsyncSession = Depends(get_session), user_id: uuid.UUID = Depends(current_user_id)):
    """Step 1: reserve a scan and hand the phone a signed upload URL."""
    scan_id = uuid.uuid4()
    scan = Scan(id=scan_id, user_id=user_id, image_key=f"scans/{user_id}/{scan_id}.jpg")
    session.add(scan)
    await session.commit()
    return ScanOut(id=scan.id, status="uploaded", upload_url=storage.upload_url(scan.image_key))


@router.post("/{scan_id}/complete", response_model=ScanOut)
async def complete_scan(
    scan_id: uuid.UUID,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user_id: uuid.UUID = Depends(current_user_id),
):
    """Step 2: the photo is uploaded; queue segmentation and tagging."""
    scan = await session.get(Scan, scan_id)
    if not scan or scan.user_id != user_id:
        raise HTTPException(404, "Scan not found")
    scan.status = "processing"
    await session.commit()
    await request.app.state.queue.enqueue_job("process_scan", str(scan.id))
    return ScanOut(id=scan.id, status="processing")


@router.get("/{scan_id}", response_model=ScanOut)
async def get_scan(
    scan_id: uuid.UUID, session: AsyncSession = Depends(get_session), user_id: uuid.UUID = Depends(current_user_id)
):
    scan = await session.get(Scan, scan_id)
    if not scan or scan.user_id != user_id:
        raise HTTPException(404, "Scan not found")
    item_ids = list(await session.scalars(select(Item.id).where(Item.scan_id == scan.id)))
    return ScanOut(id=scan.id, status=scan.status, item_ids=item_ids)
