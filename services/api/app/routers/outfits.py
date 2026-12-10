import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import current_user_id
from app.models import Item, Outfit
from app.schemas import OutfitIn, OutfitOut

router = APIRouter(prefix="/v1/outfits", tags=["avatar"])


def _out(o: Outfit) -> OutfitOut:
    return OutfitOut(id=o.id, name=o.name, item_ids=o.item_ids, occasion=o.occasion, source=o.source)


@router.get("", response_model=list[OutfitOut])
async def list_outfits(user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)):
    rows = await session.scalars(select(Outfit).where(Outfit.user_id == user_id).order_by(Outfit.created_at.desc()))
    return [_out(o) for o in rows]


@router.post("", response_model=OutfitOut, status_code=201)
async def save_outfit(
    body: OutfitIn, user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)
):
    ids = list(dict.fromkeys(body.item_ids))
    owned = await session.scalar(select(func.count()).where(Item.id.in_(ids), Item.user_id == user_id))
    if owned != len(ids):
        raise HTTPException(422, "Outfits can only use your own items")
    o = Outfit(user_id=user_id, name=body.name, item_ids=[str(i) for i in ids], occasion=body.occasion, source="manual")
    session.add(o)
    await session.commit()
    return _out(o)


@router.delete("/{outfit_id}", status_code=204)
async def delete_outfit(
    outfit_id: uuid.UUID, user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)
):
    o = await session.get(Outfit, outfit_id)
    if not o or o.user_id != user_id:
        raise HTTPException(404, "Outfit not found")
    await session.delete(o)
    await session.commit()
