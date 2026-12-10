"""S3-compatible object storage: signed URLs so the phone uploads directly."""

from functools import lru_cache

import boto3
from botocore.config import Config

from app.config import get_settings


@lru_cache
def _client(public: bool = False):
    s = get_settings()
    endpoint = (s.s3_public_endpoint_url or s.s3_endpoint_url) if public else s.s3_endpoint_url
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=s.s3_access_key,
        aws_secret_access_key=s.s3_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )


def upload_url(key: str, content_type: str = "image/jpeg", expires: int = 900) -> str:
    return _client(public=True).generate_presigned_url(
        "put_object",
        Params={"Bucket": get_settings().s3_bucket, "Key": key, "ContentType": content_type},
        ExpiresIn=expires,
    )


def download_url(key: str, expires: int = 3600) -> str:
    return _client(public=True).generate_presigned_url(
        "get_object", Params={"Bucket": get_settings().s3_bucket, "Key": key}, ExpiresIn=expires
    )


def get_bytes(key: str) -> bytes:
    obj = _client().get_object(Bucket=get_settings().s3_bucket, Key=key)
    return obj["Body"].read()


def put_bytes(key: str, data: bytes, content_type: str = "image/png") -> None:
    _client().put_object(Bucket=get_settings().s3_bucket, Key=key, Body=data, ContentType=content_type)


def ensure_bucket() -> None:
    """Create the bucket if it doesn't exist (local dev; R2 buckets are made in its dashboard)."""
    from botocore.exceptions import ClientError

    bucket = get_settings().s3_bucket
    try:
        _client().head_bucket(Bucket=bucket)
    except ClientError:
        _client().create_bucket(Bucket=bucket)
