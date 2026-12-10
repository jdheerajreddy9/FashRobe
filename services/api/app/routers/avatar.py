import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import current_user_id
from app.models import Avatar
from app.schemas import AvatarLook

router = APIRouter(prefix="/v1/avatar", tags=["avatar"])


def _look(a: Avatar | None) -> AvatarLook:
    if a is None:
        return AvatarLook()
    return AvatarLook(body_shape=a.body_template, skin_tone=a.skin_tone, hair=a.hair, **(a.config or {}))


@router.get("", response_model=AvatarLook)
async def get_avatar(user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)):
    return _look(await session.get(Avatar, user_id))


@router.put("", response_model=AvatarLook)
async def put_avatar(
    look: AvatarLook, user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)
):
    a = await session.get(Avatar, user_id) or Avatar(user_id=user_id)
    a.body_template, a.skin_tone, a.hair = look.body_shape, look.skin_tone, look.hair
    a.config = {"hair_color": look.hair_color}
    session.add(a)
    await session.commit()
    return look
