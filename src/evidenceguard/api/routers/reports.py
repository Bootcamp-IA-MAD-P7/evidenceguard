import tempfile
from datetime import date
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response
from starlette.background import BackgroundTask

from evidenceguard.api.schemas import Category
from evidenceguard.reports.case_export import build_case_zip
from evidenceguard.reports.pdf_report import build_incident_report

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get(
    "/pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
)
def get_report_pdf(start: date, end: date, category: Category) -> Response:
    """Return the PDF report of one harassment case between two dates."""
    if start > end:
        raise HTTPException(status_code=400, detail="start must be before end")
    pdf_bytes = build_incident_report(start, end, category.value)
    filename = f"evidenceguard_report_{category.value}_{start}_{end}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/zip",
    response_class=FileResponse,
    responses={200: {"content": {"application/zip": {}}}},
)
def get_case_zip(start: date, end: date, category: Category) -> FileResponse:
    """Return the case file: PDF report, evidence files and their hashes."""
    if start > end:
        raise HTTPException(status_code=400, detail="start must be before end")

    # Built on disk because videos can be too large to hold in memory.
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as temporary:
        path = Path(temporary.name)
    try:
        build_case_zip(start, end, category.value, path)
    except Exception:
        path.unlink(missing_ok=True)
        raise

    return FileResponse(
        path,
        media_type="application/zip",
        filename=f"evidenceguard_case_{category.value}_{start}_{end}.zip",
        # The temporary file is deleted once it has been sent.
        background=BackgroundTask(path.unlink, missing_ok=True),
    )
