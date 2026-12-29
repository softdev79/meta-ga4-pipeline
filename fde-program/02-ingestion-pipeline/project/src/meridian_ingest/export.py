"""Write a big export without ever holding it in memory, then prove it arrived complete."""
from __future__ import annotations

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .sources import Source


def export(source: Source, entity: str, folder: Path, batch_size: int = 1000) -> dict:
    """Stream one entity to `<entity>.ndjson.gz` plus a manifest with the row count and checksum.

    The file is written under a temporary name and renamed at the end. A reader can therefore never
    pick up a half-written file: it either is not there yet, or it is complete.
    """
    folder.mkdir(parents=True, exist_ok=True)
    final, partial = folder / f"{entity}.ndjson.gz", folder / f"{entity}.ndjson.gz.partial"
    rows = 0
    with gzip.open(partial, "wt", encoding="utf-8", compresslevel=6) as out:
        for batch in source.stream(entity, size=batch_size):
            for row in batch:
                out.write(json.dumps(row, default=str, ensure_ascii=False) + "\n")
            rows += len(batch)
    partial.replace(final)
    manifest = {"entity": entity, "file": final.name, "rows": rows, "bytes": final.stat().st_size,
                "sha256": sha256(final), "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (folder / f"{entity}.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def upload(folder: Path, entity: str, bucket: str, day: str, s3=None) -> list[str]:
    """Send the data file first and the manifest last. The manifest's arrival means "the file is ready"."""
    if s3 is None:
        import boto3
        s3 = boto3.client("s3")
    keys = []
    for name in (f"{entity}.ndjson.gz", f"{entity}.manifest.json"):
        key = f"landing/{entity}/dt={day}/{name}"
        s3.upload_file(str(folder / name), bucket, key)
        keys.append(key)
    return keys
