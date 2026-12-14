import os
from datetime import datetime

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq

from evidenceguard.agent.tools import TOOLS
from evidenceguard.diary.chatbot import build_system_prompt, format_for_model
from evidenceguard.diary.database import (
    get_messages_with_dates,
    init_db,
    save_message,
)

load_dotenv()

TOOLS_PROMPT = (
    " You can query the recorded incidents with your tools. Use them whenever "
    "the person asks about past incidents, dates or counts, and never invent "
    "incidents. Dates passed to a tool must use the format YYYY-MM-DD, "
    "resolved from the dates in the message tags."
)


def build_agent():
    """Create the agent: the Groq model, the read-only tools and the prompt."""
    model = ChatGroq(model=os.getenv("GROQ_MODEL"))
    return create_agent(
        model,
        TOOLS,
        system_prompt=build_system_prompt() + TOOLS_PROMPT,
    )


def chat_with_agent(user_text: str) -> str:
    """Send one message to the agent with the stored history and return the reply."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    messages = [format_for_model(m) for m in get_messages_with_dates()]
    messages.append(
        format_for_model({"role": "user", "content": user_text, "created_at": now})
    )

    result = build_agent().invoke({"messages": messages})
    reply = result["messages"][-1].content

    # Save the original text, without the tag, only after the agent answered.
    save_message("user", user_text)
    save_message("assistant", reply)
    return reply


if __name__ == "__main__":
    init_db()
    print("EvidenceGuard agent. Type 'exit' to quit.")
    while True:
        text = input("You: ").strip()
        if text.lower() == "exit":
            break
        if text:
            print(f"Assistant: {chat_with_agent(text)}")
            