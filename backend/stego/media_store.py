"""Shared media storage backed by MongoDB GridFS.

Files are addressed by SHA-256 so any machine using the same backend can
retrieve the exact cover/stego bytes. This is intentionally cloud-safe:
Render's ephemeral filesystem is never used for persistent media.
"""
from __future__ import annotations

from bson import ObjectId
from gridfs import GridFSBucket

from configuration import db

_bucket = GridFSBucket(db, bucket_name="stego_media")
_files = db["stego_media.files"]


def save(kind: str, content_hash: str, data: bytes, ext: str, original_name: str | None = None) -> str:
    """Store bytes once and return a stable GridFS file id string."""
    filename = f"{kind}/{content_hash}{ext}"
    existing = _files.find_one({"filename": filename, "metadata.content_hash": content_hash})
    if existing:
        return str(existing["_id"])

    file_id = _bucket.upload_from_stream(
        filename,
        data,
        metadata={
            "kind": kind,
            "content_hash": content_hash,
            "original_name": original_name or "",
        },
    )
    return str(file_id)


def load(file_id: str | ObjectId | None) -> bytes | None:
    """Load bytes from GridFS using the stored file id."""
    if not file_id:
        return None
    try:
        oid = file_id if isinstance(file_id, ObjectId) else ObjectId(str(file_id))
        return _bucket.open_download_stream(oid).read()
    except Exception:
        return None
