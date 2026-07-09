from __future__ import annotations

import json
from datetime import date
from pathlib import Path


def build_s3_key(prefix: str, source: str, run_date: date, filename: str) -> str:
    clean_prefix = prefix.strip("/")
    return f"{clean_prefix}/source={source}/run_date={run_date.isoformat()}/{filename}"


def upload_directory_to_s3(
    *,
    local_dir: Path,
    bucket: str,
    prefix: str,
    run_date: date,
    aws_profile: str | None,
    aws_region: str,
) -> list[str]:
    import boto3

    if not bucket:
        raise ValueError("S3_BUCKET is required for upload-s3.")

    session_kwargs = {"region_name": aws_region}
    if aws_profile:
        session_kwargs["profile_name"] = aws_profile
    session = boto3.Session(**session_kwargs)
    s3_client = session.client("s3")

    uploaded_keys: list[str] = []
    run_partition = f"run_date={run_date.isoformat()}"
    audit_file = local_dir / "audit" / run_partition / "scrape_audit.jsonl"
    allowed_sources = {"audit"}
    if audit_file.exists():
        with audit_file.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    allowed_sources.add(json.loads(line)["source"])

    for path in local_dir.rglob("*"):
        if not path.is_file():
            continue
        relative_parts = path.relative_to(local_dir).parts
        if run_partition not in relative_parts:
            continue
        partition_index = relative_parts.index(run_partition)
        source = relative_parts[partition_index - 1] if partition_index > 0 else "unknown"
        if source not in allowed_sources:
            continue
        filename = relative_parts[-1]
        key = build_s3_key(prefix, source, run_date, filename)
        s3_client.upload_file(str(path), bucket, key)
        uploaded_keys.append(key)
    return uploaded_keys
