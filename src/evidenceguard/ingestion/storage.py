"""Storage of uploaded evidence files and their SHA-256 fingerprint."""

import hashlib
import uuid
from pathlib import Path
from typing import BinaryIO

EVIDENCE_DIR = Path("data") / "evidence"
CHUNK_SIZE = 1024 * 1024

MEDIA_TYPES = {
    ".mp3": "audio", ".m4a": "audio", ".wav": "audio",
    ".ogg": "audio", ".aac": "audio", ".flac": "audio",
    ".mp4": "video", ".mov": "video", ".mkv": "video",
    ".avi": "video", ".webm": "video",
    ".jpg": "image", ".jpeg": "image", ".png": "image",
    ".webp": "image", ".heic": "image",
}


def detect_media_type(filename: str) -> str | None:
    """Return 'audio', 'video' or 'image' from the file extension, or None."""
    return MEDIA_TYPES.get(Path(filename).suffix.lower())


def store_upload(source: BinaryIO, filename: str) -> tuple[Path, str]:
    """Write an uploaded file to disk and return its path and SHA-256 hash.

    The file is read in chunks and hashed while it is written, so large
    videos never have to fit in memory. The stored name is random and only
    the extension is kept, which prevents path tricks in the original name.
    """
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    destination = EVIDENCE_DIR / f"{uuid.uuid4().hex}{Path(filename).suffix.lower()}"
    digest = hashlib.sha256()
    with destination.open("wb") as output:
        while chunk := source.read(CHUNK_SIZE):
            digest.update(chunk)
            output.write(chunk)
    return destination, digest.hexdigest()
