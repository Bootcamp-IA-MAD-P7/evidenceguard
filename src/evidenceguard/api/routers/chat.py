import logging

from fastapi import APIRouter, HTTPException

from evidenceguard.agent.agent import chat_with_agent
from evidenceguard.api.schemas import ChatRequest, ChatResponse, Message
from evidenceguard.diary.database import get_messages_with_dates

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def post_chat(request: ChatRequest) -> ChatResponse:
    """Send a message to the diary chatbot and return its reply."""
    try:
        reply = chat_with_agent(request.message)
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(status_code=502, detail="Assistant unavailable") from None
    return ChatResponse(reply=reply)


@router.get("/messages", response_model=list[Message])
def list_messages() -> list[dict[str, str]]:
    """Return the stored conversation with its dates."""
    return get_messages_with_dates()
