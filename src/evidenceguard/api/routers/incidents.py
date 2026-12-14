from datetime import date

from fastapi import APIRouter, HTTPException

from evidenceguard.api.schemas import Category, Incident, IncidentCreate
from evidenceguard.diary.database import get_incidents, save_incident

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("", response_model=list[Incident])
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


@router.post("", response_model=Incident, status_code=201)
def create_incident(incident: IncidentCreate) -> Incident:
    """Register a new incident and return it with its id."""
    incident_id = save_incident(
        incident.event_date.isoformat(),
        incident.category.value,
        incident.description,
    )
    return Incident(id=incident_id, **incident.model_dump())
