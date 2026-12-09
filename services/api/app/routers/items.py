import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import storage
from app.db import get_session
from app.deps import current_user_id
from app.models import Item
from app.schemas import ItemOut, ItemUpdate

router = APIRouter(prefix="/v1/items", tags=["wardrobe"])


def to_out(item: Item) -> ItemOut:
    out = ItemOut.model_validate(item)
    out.cutout_url = storage.download_url(item.cutout_key) if item.cutout_key else None
    return out


@router.get("", response_model=list[ItemOut])
async def list_items(session: AsyncSession = Depends(get_session), user_id: uuid.UUID = Depends(current_user_id)):
    rows = await session.scalars(
        select(Item).where(Item.user_id == user_id, Item.status != "donated").order_by(Item.created_at.desc())
    )
    return [to_out(i) for i in rows]


@router.patch("/{item_id}", response_model=ItemOut)
async def update_item(
    item_id: uuid.UUID,
    body: ItemUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: uuid.UUID = Depends(current_user_id),
):
    item = await session.get(Item, item_id)
    if not item or item.user_id != user_id:
        raise HTTPException(404, "Item not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    await session.commit()
    return to_out(item)
