import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.stylist import Piece, candidates, pick_outfits
from app.db import get_session
from app.deps import current_user_id
from app.models import Item
from app.schemas import OutfitRequest, OutfitSuggestion

router = APIRouter(prefix="/v1/stylist", tags=["stylist"])


@router.post("/outfits", response_model=list[OutfitSuggestion])
async def suggest_outfits(
    body: OutfitRequest,
    session: AsyncSession = Depends(get_session),
    user_id: uuid.UUID = Depends(current_user_id),
):
    rows = await session.scalars(select(Item).where(Item.user_id == user_id, Item.status == "active"))
    pieces = [Piece(i.id, i.category, i.slot, tuple(i.colors or ()), i.formality) for i in rows]
    combos = candidates(pieces, body.occasion.lower())
    picked = await pick_outfits(combos, body.occasion, body.temperature_c)
    return [OutfitSuggestion(item_ids=[p.id for p in combo], reason=reason) for combo, reason in picked]
