from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from evidenceguard.diary.chatbot import chat
from evidenceguard.diary.database import get_messages_with_dates, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create the database tables when the API starts."""
    init_db()
    yield


app = FastAPI(title="EvidenceGuard API", lifespan=lifespan)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
def post_chat(request: ChatRequest) -> ChatResponse:
    """Send a message to the diary chatbot and return its reply."""
    return ChatResponse(reply=chat(request.message))


@app.get("/messages")
def list_messages() -> list[dict[str, str]]:
    """Return the stored conversation with its dates."""
    return get_messages_with_dates()