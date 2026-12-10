import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import current_user_id
from app.models import User

router = APIRouter(prefix="/v1/me", tags=["account"])


@router.get("")
async def me(user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    return {"id": user_id, "email": user.email if user else None}


@router.delete("", status_code=204)
async def delete_account(user_id: uuid.UUID = Depends(current_user_id), session: AsyncSession = Depends(get_session)):
    """Deletes all of the user's data here (rows cascade). TODO: also purge their storage objects."""
    await session.execute(delete(User).where(User.id == user_id))
    await session.commit()
