import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import current_user_id
from app.models import PricePoint, Product, Watch
from app.schemas import DealOut

router = APIRouter(prefix="/v1/deals", tags=["deals"])


@router.get("", response_model=list[DealOut])
async def list_deals(session: AsyncSession = Depends(get_session), user_id: uuid.UUID = Depends(current_user_id)):
    """Latest price for each product the user watches. Deal sources arrive in milestone 6."""
    watches = list(
        await session.scalars(
            select(Watch).where(Watch.user_id == user_id, Watch.active, Watch.product_id.is_not(None))
        )
    )
    deals: list[DealOut] = []
    for w in watches:
        product = await session.get(Product, w.product_id)
        latest = await session.scalar(
            select(PricePoint).where(PricePoint.product_id == w.product_id).order_by(PricePoint.seen_at.desc())
        )
        if not product or not latest:
            continue
        deals.append(
            DealOut(
                product_id=product.id,
                title=product.title,
                brand=product.brand,
                price=latest.price,
                currency=latest.currency,
                affiliate_url=product.affiliate_url,
                image_url=product.image_url,
                below_target=w.target_price is not None and latest.price <= w.target_price,
            )
        )
    return deals
