import os
from datetime import date, datetime

from dotenv import load_dotenv
from groq import Groq

from evidenceguard.diary.database import (
    get_messages_with_dates,
    init_db,
    save_message,
)

load_dotenv()

SYSTEM_PROMPT = (
    "You are a diary assistant that helps a person document harassment "
    "incidents. Reply briefly and acknowledge what the person says. Ask at "
    "most one or two short follow-up questions, and never ask again for "
    "information the person already gave earlier in the conversation. "
    "Every user message starts with a tag like [written on YYYY-MM-DD "
    "HH:MM:SS] that says when it was written. Use it to resolve words such "
    "as 'today', 'yesterday', 'last Saturday' or 'last month'. If a date is "
    "vague, such as 'a few months ago', do not invent an exact date. Never "
    "repeat the tag in your replies. Stay neutral and do not give legal "
    "conclusions. Always reply in the same language the person writes in."
)


def build_system_prompt() -> str:
    """Return the instructions plus today's date and weekday."""
    today = date.today().strftime("%A, %Y-%m-%d")
    return f"{SYSTEM_PROMPT} Today is {today}."


def format_for_model(message: dict[str, str]) -> dict[str, str]:
    """Prefix user messages with the moment they were written."""
    if message["role"] == "user":
        text = f"[written on {message['created_at']}] {message['content']}"
    else:
        text = message["content"]
    return {"role": message["role"], "content": text}


def chat(user_text: str) -> str:
    """Send one message to the model with the stored history and return the reply."""
    client = Groq()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    messages = [{"role": "system", "content": build_system_prompt()}]
    messages += [format_for_model(m) for m in get_messages_with_dates()]
    messages.append(
        format_for_model({"role": "user", "content": user_text, "created_at": now})
    )

    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=messages,
    )
    reply = response.choices[0].message.content

    # Save the original text, without the tag, only after the model answered.
    save_message("user", user_text)
    save_message("assistant", reply)
    return reply


if __name__ == "__main__":
    init_db()
    print("EvidenceGuard diary. Type 'exit' to quit.")
    while True:
        text = input("You: ").strip()
        if text.lower() == "exit":
            break
        if text:
            print(f"Assistant: {chat(text)}")