from fastapi import APIRouter

from evidenceguard.api.schemas import ChatRequest, ChatResponse, Message
from evidenceguard.agent.agent import chat_with_agent
from evidenceguard.diary.database import get_messages_with_dates

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def post_chat(request: ChatRequest) -> ChatResponse:
    """Send a message to the diary chatbot and return its reply."""
    return ChatResponse(reply=chat_with_agent(request.message))


@router.get("/messages", response_model=list[Message])
def list_messages() -> list[dict[str, str]]:
    """Return the stored conversation with its dates."""
    return get_messages_with_dates()
