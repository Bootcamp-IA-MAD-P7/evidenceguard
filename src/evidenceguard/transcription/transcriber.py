"""Local speech-to-text transcription for audio and video evidence."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from faster_whisper import WhisperModel

load_dotenv()

MODEL_SIZE = os.getenv("WHISPER_MODEL", "small")

DEFAULT_PROMPT = (
    "Grabación del proyecto EvidenceGuard, un diario de incidentes de acoso."
)

_model: WhisperModel | None = None


@dataclass
class Segment:
    """A transcribed fragment with its position in the media file, in seconds."""

    start: float
    end: float
    text: str


def _get_model() -> WhisperModel:
    """Load the model once and reuse it, because loading is slow."""
    global _model
    if _model is None:
        _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    return _model


def transcribe_file(
    path: str | Path,
    language: str = "es",
    vad_filter: bool = True,
    initial_prompt: str | None = DEFAULT_PROMPT,
) -> list[Segment]:
    """Transcribe an audio or video file and return timestamped segments.

    The voice activity filter uses a low threshold so quiet voices are kept.
    """
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"Media file not found: {file_path}")

    segments, _info = _get_model().transcribe(
        str(file_path),
        language=language,
        vad_filter=vad_filter,
        vad_parameters={"threshold": 0.3},
        initial_prompt=initial_prompt,
    )
    # transcribe() returns a lazy generator: the work happens while iterating.
    return [Segment(s.start, s.end, s.text.strip()) for s in segments]


if __name__ == "__main__":
    import sys

    for seg in transcribe_file(sys.argv[1]):
        print(f"[{seg.start:7.2f} - {seg.end:7.2f}] {seg.text}")
        