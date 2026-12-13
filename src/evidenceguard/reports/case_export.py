"""ZIP case file: PDF report, original evidence files and their SHA-256."""

import hashlib
import zipfile
from datetime import date
from pathlib import Path

from evidenceguard.diary.database import get_evidence, get_incidents
from evidenceguard.ingestion.storage import CHUNK_SIZE
from evidenceguard.reports.pdf_report import CATEGORY_LABELS, DISCLAIMER, build_incident_report

README_NAME = "LEEME.txt"
REPORT_NAME = "informe.pdf"
CHECKSUMS_NAME = "SHA256SUMS.txt"


def _add_file(archive: zipfile.ZipFile, source: Path, name: str) -> str:
    """Copy a file into the ZIP and return the SHA-256 of the copied bytes."""
    digest = hashlib.sha256()
    info = zipfile.ZipInfo.from_file(source, name)
    with source.open("rb") as data, archive.open(info, "w", force_zip64=True) as entry:
        while chunk := data.read(CHUNK_SIZE):
            digest.update(chunk)
            entry.write(chunk)
    return digest.hexdigest()


def _add_evidence(
    archive: zipfile.ZipFile, incident: dict, item: dict
) -> tuple[list[str], str | None]:
    """Add one piece of evidence and describe it.

    Returns the lines for the README and the line for the checksum file.
    The checksum file keeps the hash recorded at upload time, so a file
    changed afterwards fails the check.
    """
    source = Path(item["file_path"] or "")
    stem = f"{incident['event_date']}_incidente-{incident['id']}_prueba-{item['id']}"
    name = f"pruebas/{stem}{source.suffix.lower()}"

    if not source.is_file():
        return [f"  - {name}: NO INCLUIDA, no se encuentra el archivo original."], None

    current = _add_file(archive, source, name)
    recorded = item["sha256"]
    if current == recorded:
        status = "Sin cambios desde que se subió."
    else:
        status = "ATENCIÓN: no coincide con la huella registrada al subirlo."

    lines = [
        f"  - {name}",
        f"    Subida el: {item['created_at']}",
        f"    Huella SHA-256 registrada: {recorded or 'no registrada'}",
        f"    Comprobación: {status}",
    ]
    if item["transcript"]:
        transcript_name = f"transcripciones/{stem}.txt"
        archive.writestr(
            transcript_name,
            item["transcript"].encode("utf-8-sig"),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        lines.append(f"    Transcripción automática (puede tener errores): {transcript_name}")

    return lines, f"{recorded}  {name}" if recorded else None


def build_case_zip(start: date, end: date, category: str, destination: Path) -> None:
    """Write the case file of one harassment category between two dates."""
    incidents = get_incidents(
        start=start.isoformat(),
        end=end.isoformat(),
        category=category,
    )
    label = CATEGORY_LABELS.get(category, category)
    readme = [
        f"EvidenceGuard - Expediente de acoso {label.lower()}",
        f"Periodo: {start:%d/%m/%Y} - {end:%d/%m/%Y}",
        "",
        "CONTENIDO",
        f"  {REPORT_NAME}: cronología de los incidentes.",
        "  pruebas/: archivos originales aportados.",
        "  transcripciones/: texto de los audios y vídeos.",
        f"  {CHECKSUMS_NAME}: huellas SHA-256 para comprobar los archivos.",
        "",
        "INCIDENTES Y PRUEBAS",
    ]
    checksums: list[str] = []

    # Media files are already compressed, so they are stored as they are.
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr(REPORT_NAME, build_incident_report(start, end, category))

        for incident in incidents:
            event_date = date.fromisoformat(incident["event_date"])
            readme += ["", f"{event_date:%d/%m/%Y}: {incident['description']}"]
            evidence = get_evidence(incident["id"])
            if not evidence:
                readme.append("  Sin pruebas adjuntas.")
            for item in evidence:
                lines, checksum = _add_evidence(archive, incident, item)
                readme += lines
                if checksum:
                    checksums.append(checksum)

        readme += [
            "",
            "CÓMO COMPROBAR LAS HUELLAS",
            "Descomprima la carpeta y ejecute en una terminal (Linux o Git Bash):",
            f"  sha256sum -c {CHECKSUMS_NAME}",
            "",
            DISCLAIMER,
        ]
        archive.writestr(
            README_NAME,
            "\r\n".join(readme).encode("utf-8-sig"),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        archive.writestr(CHECKSUMS_NAME, "".join(f"{line}\n" for line in checksums))
