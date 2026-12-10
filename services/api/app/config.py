from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://fashrobe:fashrobe@localhost:5432/fashrobe"
    redis_url: str = "redis://localhost:6379"

    # S3-compatible object storage (SeaweedFS locally, Cloudflare R2 in production).
    s3_endpoint_url: str = "http://localhost:8333"
    s3_public_endpoint_url: str | None = None  # what the phone uses, if different
    s3_bucket: str = "fashrobe"
    s3_access_key: str = "fashrobe"
    s3_secret_key: str = "fashrobe-secret"

    # Claude. The SDK also accepts an `ant auth login` profile instead of a key.
    anthropic_api_key: str | None = None
    claude_model: str = "claude-opus-5-5"

    # Segmentation runs on a GPU host; see app/ai/segment.py.
    segmentation_url: str | None = None
    segmentation_token: str | None = None

    # Supabase Auth. When supabase_url is unset the API runs in dev mode and
    # every request acts as dev_user_id (no login needed for local testing).
    supabase_url: str | None = None  # e.g. https://abcd1234.supabase.co
    supabase_jwt_audience: str = "authenticated"
    dev_user_id: str = "00000000-0000-0000-0000-000000000001"


@lru_cache
def get_settings() -> Settings:
    return Settings()
