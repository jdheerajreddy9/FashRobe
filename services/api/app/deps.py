"""Request authentication.

The app signs in with Supabase Auth and sends its access token as
`Authorization: Bearer <token>`. We verify it locally against the project's
public signing keys (JWKS, ES256/RS256), so no call to Supabase per request.
Projects must use asymmetric JWT signing keys (the Supabase default for new
projects); legacy HS256 tokens are rejected.
"""

import uuid
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_session
from app.models import User

bearer = HTTPBearer(auto_error=False)


@lru_cache
def _jwks_client(supabase_url: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(f"{supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json", cache_keys=True)


def verify_token(token: str) -> dict:
    s = get_settings()
    assert s.supabase_url
    try:
        key = _jwks_client(s.supabase_url).get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            key.key,
            algorithms=["ES256", "RS256"],
            audience=s.supabase_jwt_audience,
            issuer=f"{s.supabase_url.rstrip('/')}/auth/v1",
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token") from exc


async def current_user_id(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_session),
) -> uuid.UUID:
    s = get_settings()
    if not s.supabase_url:
        user_id, email = uuid.UUID(s.dev_user_id), None
    else:
        if creds is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in required")
        claims = verify_token(creds.credentials)
        user_id, email = uuid.UUID(claims["sub"]), claims.get("email")

    # First request from a new user creates their row (Supabase owns the account).
    await session.execute(
        insert(User).values(id=user_id, email=email, currency="USD", style_prefs={}).on_conflict_do_nothing()
    )
    await session.commit()
    return user_id
