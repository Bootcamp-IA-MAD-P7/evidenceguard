from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from evidenceguard.api.schemas import Category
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
