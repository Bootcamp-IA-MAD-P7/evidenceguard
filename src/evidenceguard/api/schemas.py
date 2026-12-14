from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from evidenceguard.diary.database import CATEGORIES

# Enum built from the CATEGORIES constant, so FastAPI validates the value
# and the /docs page shows the allowed options as a dropdown.
Category = StrEnum("Category", CATEGORIES)


class HealthResponse(BaseModel):
    status: str


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    reply: str


class Message(BaseModel):
    role: str
    content: str
    created_at: str


class IncidentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    event_date: date
    category: Category
    description: str = Field(min_length=1)


class Incident(BaseModel):
    id: int
    event_date: date
    category: Category
    description: str


class MonthCount(BaseModel):
    month: str
    count: int


class Stats(BaseModel):
    total: int
    by_category: dict[str, int]
    by_month: list[MonthCount]


class Evidence(BaseModel):
    id: int
    incident_id: int
    media_type: str
    sha256: str | None
    transcript: str | None
    created_at: str 


class Verification(BaseModel):
    evidence_id: int
    stored_sha256: str
    current_sha256: str
    intact: bool
    