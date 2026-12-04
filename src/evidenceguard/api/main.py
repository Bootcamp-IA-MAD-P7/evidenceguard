from contextlib import asynccontextmanager
from datetime import date
from enum import StrEnum

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from evidenceguard.diary.chatbot import chat
from evidenceguard.diary.database import (
    CATEGORIES,
    get_incidents,
    get_messages_with_dates,
    init_db,
    save_incident,
)
from evidenceguard.reports.pdf_report import build_incident_report

# Enum built from the CATEGORIES constant, so FastAPI validates the value
# and the /docs page shows the allowed options as a dropdown.
Category = StrEnum("Category", CATEGORIES)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the database tables when the API starts."""
    init_db()
    yield


app = FastAPI(title="EvidenceGuard API", lifespan=lifespan)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    reply: str


class IncidentCreate(BaseModel):
    event_date: date
    category: Category
    description: str = Field(min_length=1)


class Incident(BaseModel):
    id: int
    event_date: date
    category: Category
    description: str


@app.get("/health")
def health() -> dict[str, str]:
    """Confirm that the API is running."""
    return {"status": "ok"}


@app.get("/categories")
def list_categories() -> list[str]:
    """Return the harassment categories the API accepts."""
    return list(CATEGORIES)


@app.post("/chat", response_model=ChatResponse)
def post_chat(request: ChatRequest) -> ChatResponse:
    """Send a message to the diary chatbot and return its reply."""
    return ChatResponse(reply=chat(request.message))


@app.get("/messages")
def list_messages() -> list[dict[str, str]]:
    """Return the stored conversation with its dates."""
    return get_messages_with_dates()


@app.get("/incidents", response_model=list[Incident])
def list_incidents(
    start: date | None = None,
    end: date | None = None,
    category: Category | None = None,
) -> list[dict]:
    """Return incidents, optionally filtered by date range and category."""
    if start and end and start > end:
        raise HTTPException(status_code=400, detail="start must be before end")
    return get_incidents(
        start=start.isoformat() if start else None,
        end=end.isoformat() if end else None,
        category=category.value if category else None,
    )


@app.post("/incidents", response_model=Incident, status_code=201)
def create_incident(incident: IncidentCreate) -> Incident:
    """Register a new incident and return it with its id."""
    incident_id = save_incident(
        incident.event_date.isoformat(),
        incident.category.value,
        incident.description,
    )
    return Incident(id=incident_id, **incident.model_dump())


@app.get(
    "/reports/pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
)
def get_report_pdf(
    start: date,
    end: date,
    category: Category,
) -> Response:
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
