import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from evidenceguard.api.routers import chat, evidence, incidents, reports, stats, system
from evidenceguard.diary.database import ensure_evidence_file_path, init_db

API_PREFIX = "/api/v1"

# Frontend addresses allowed to call the API from the browser.
# Override with a comma-separated list in the CORS_ORIGINS variable of .env.
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the database tables when the API starts."""
    init_db()
    ensure_evidence_file_path()
    yield


app = FastAPI(
    title="EvidenceGuard API",
    description=(
        "Diary chatbot and evidence log for harassment cases: incidents by "
        "category, statistics and PDF reports."
    ),
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

for router in (
    system.router,
    chat.router,
    incidents.router,
    evidence.router,
    stats.router,
    reports.router,
):
    app.include_router(router, prefix=API_PREFIX)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    """Send visitors of the base address to the interactive docs."""
    return RedirectResponse(url="/docs")
