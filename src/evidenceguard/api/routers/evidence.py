import hashlib
import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse


from evidenceguard.api.schemas import Evidence, Verification
from evidenceguard.diary.database import get_evidence, get_incidents, save_evidence
from evidenceguard.ingestion.storage import detect_media_type, store_upload
from evidenceguard.transcription.transcriber import transcribe_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/incidents", tags=["Evidence"])


def _transcribe(path: Path) -> str | None:
    """Transcribe a media file into timestamped lines, or None if it fails."""
    try:
        segments = transcribe_file(path)
    except Exception:
        logger.exception("Transcription failed for %s", path)
        return None
    lines = [
        f"[{int(s.start) // 60:02d}:{int(s.start) % 60:02d}] {s.text}"
        for s in segments
    ]
    return "\n".join(lines) or None


@router.post("/{incident_id}/evidence", response_model=Evidence, status_code=201)
def upload_evidence(incident_id: int, file: UploadFile) -> dict:
    """Attach an audio, video or image file to an incident.

        The file is stored with its SHA-256 hash. Audio and video are also
    transcribed with Whisper.
    """
    if not any(item["id"] == incident_id for item in get_incidents()):
        raise HTTPException(status_code=404, detail="Incident not found")

    filename = file.filename or ""
    media_type = detect_media_type(filename)
    if media_type is None:
        raise HTTPException(status_code=415, detail="Unsupported file type")

    path, sha256 = store_upload(file.file, filename)
    transcript = _transcribe(path) if media_type in ("audio", "video") else None

    evidence_id = save_evidence(
        incident_id,
        media_type,
        sha256=sha256,
        transcript=transcript,
        file_path=str(path),
    )
    return next(e for e in get_evidence(incident_id) if e["id"] == evidence_id)


@router.get("/{incident_id}/evidence", response_model=list[Evidence])
def list_evidence(incident_id: int) -> list[dict]:
    """Return the evidence attached to one incident, oldest first."""
    if not any(item["id"] == incident_id for item in get_incidents()):
        raise HTTPException(status_code=404, detail="Incident not found")
    return get_evidence(incident_id)


@router.get("/{incident_id}/evidence/{evidence_id}/verify", response_model=Verification)
def verify_evidence(incident_id: int, evidence_id: int) -> dict:
    """Recompute the SHA-256 of a stored file and compare it with the saved one."""
    item = next((e for e in get_evidence(incident_id) if e["id"] == evidence_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Evidence not found")

    path = Path(item["file_path"] or "")
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Evidence file not found")

    with path.open("rb") as source:
        current = hashlib.file_digest(source, "sha256").hexdigest()

    return {
        "evidence_id": evidence_id,
        "stored_sha256": item["sha256"],
        "current_sha256": current,
        "intact": current == item["sha256"],
    }


@router.get("/{incident_id}/evidence/{evidence_id}/file", response_class=FileResponse)
def get_evidence_file(incident_id: int, evidence_id: int) -> FileResponse:
    """Send a stored evidence file so the dashboard can show or play it."""
    item = next((e for e in get_evidence(incident_id) if e["id"] == evidence_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Evidence not found")


    path = Path(item["file_path"] or "")
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Evidence file not found")

    return FileResponse(path)
