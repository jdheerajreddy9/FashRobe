import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import HTTPException

from app import deps
from app.config import get_settings

URL = "https://test.supabase.co"


@pytest.fixture
def signing_key(monkeypatch):
    key = ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setenv("SUPABASE_URL", URL)
    get_settings.cache_clear()

    class FakeJWKS:
        def get_signing_key_from_jwt(self, token):
            return jwt.PyJWK.from_dict(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key(), as_dict=True), "ES256")

    monkeypatch.setattr(deps, "_jwks_client", lambda url: FakeJWKS())
    yield key
    get_settings.cache_clear()


def make_token(key, **overrides) -> str:
    claims = {
        "sub": str(uuid.uuid4()),
        "aud": "authenticated",
        "iss": f"{URL}/auth/v1",
        "exp": int(time.time()) + 60,
        **overrides,
    }
    return jwt.encode(claims, key, algorithm="ES256")


def test_valid_token_returns_claims(signing_key):
    token = make_token(signing_key, email="a@example.com")
    assert deps.verify_token(token)["email"] == "a@example.com"


@pytest.mark.parametrize(
    "overrides", [{"exp": int(time.time()) - 10}, {"aud": "anon"}, {"iss": "https://evil.example/auth/v1"}]
)
def test_bad_tokens_rejected(signing_key, overrides):
    with pytest.raises(HTTPException) as err:
        deps.verify_token(make_token(signing_key, **overrides))
    assert err.value.status_code == 401


def test_token_from_other_key_rejected(signing_key):
    other = ec.generate_private_key(ec.SECP256R1())
    with pytest.raises(HTTPException):
        deps.verify_token(make_token(other))
