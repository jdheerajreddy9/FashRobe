import uuid

from app.config import get_settings


def current_user_id() -> uuid.UUID:
    """Single-user MVP. Replace with real auth (Supabase Auth or Clerk JWT) in milestone 1."""
    return uuid.UUID(get_settings().dev_user_id)
