"""Vérifie que les services Docker de `make up` répondent (vrais services, pas de mocks)."""

import os

import boto3
import httpx
import psycopg
import pytest
import redis

pytestmark = pytest.mark.integration


def test_postgres_has_pgvector() -> None:
    url = os.environ.get("DATABASE_URL", "postgresql://findme:findme@localhost:5432/findme")
    with psycopg.connect(url) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        row = conn.execute("SELECT '[1,0,0]'::vector <=> '[0,1,0]'::vector").fetchone()
        assert row is not None
        assert row[0] == pytest.approx(1.0)
        version = conn.execute("SHOW server_version").fetchone()
        assert version is not None
        assert str(version[0]).startswith("16")


def test_redis_responds() -> None:
    client = redis.Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    assert client.ping() is True


def test_minio_bucket_exists_and_is_private() -> None:
    endpoint = os.environ.get("S3_ENDPOINT", "http://localhost:9000")
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=os.environ.get("S3_ACCESS_KEY", "findme"),
        aws_secret_access_key=os.environ.get("S3_SECRET_KEY", "findme-secret"),
        region_name="us-east-1",
    )
    bucket = os.environ.get("S3_BUCKET", "findme")
    s3.head_bucket(Bucket=bucket)
    key = "healthcheck/ping.txt"
    s3.put_object(Bucket=bucket, Key=key, Body=b"ok")
    try:
        assert s3.get_object(Bucket=bucket, Key=key)["Body"].read() == b"ok"
        # Sans signature, l'objet doit rester inaccessible (bucket privé).
        anonymous = httpx.get(f"{endpoint}/{bucket}/{key}")
        assert anonymous.status_code == 403
    finally:
        s3.delete_object(Bucket=bucket, Key=key)
