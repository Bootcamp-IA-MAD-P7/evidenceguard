from fastapi import APIRouter

from evidenceguard.api.schemas import HealthResponse
from evidenceguard.diary.database import CATEGORIES

router = APIRouter(tags=["System"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Confirm that the API is running."""
    return HealthResponse(status="ok")


@router.get("/categories", response_model=list[str])
def list_categories() -> list[str]:
    """Return the harassment categories the API accepts."""
    return list(CATEGORIES)
