from ai_engine import answer
from database import add_message, get_messages
from web_search import search


def needs_search(message: str) -> bool:
    terms = (
        "current", "latest", "today", "recent", "this week", "this year",
        "news", "updated", "2025", "2026", "price", "weather",
    )
    lower = message.lower()
    return any(term in lower for term in terms)


def chat(conversation_id: int, user_message: str, stream=False):
    history = get_messages(conversation_id)
    messages = [
        {
            "role": "system",
            "content": (
                "You are ASSIGNMATE AI, a professional, accurate, and helpful AI assistant "
                "for academics and general conversations. Explain clearly, admit uncertainty, "
                "and never execute or claim to execute code."
            ),
        }
    ]
    messages.extend(
        {"role": row["role"], "content": row["content"]}
        for row in history
        if row["role"] in ("user", "assistant")
    )

    if needs_search(user_message):
        search_data = search(user_message)
        if search_data.get("error"):
            supplement = f"\n\nWeb search notice: {search_data['error']}"
        else:
            source_lines = [
                f"- [{item['title']}]({item['url']}): {item['content']}"
                for item in search_data.get("results", [])
                if item.get("url")
            ]
            supplement = (
                "\n\nUse the following recent web-search evidence. Analyze trustworthy "
                "sources and include clickable source links in your answer:\n"
                + ("\n".join(source_lines) or "No source results were returned.")
            )
            if search_data.get("answer"):
                supplement += f"\nSearch summary: {search_data['answer']}"
        messages.append({"role": "user", "content": user_message + supplement})
    else:
        messages.append({"role": "user", "content": user_message})

    add_message(conversation_id, "user", user_message)
    response = answer(messages)
    add_message(conversation_id, "assistant", response)
    return response
