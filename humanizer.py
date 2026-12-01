from ai_engine import answer


def humanize(text: str, style: str, length: str):
    if not text.strip():
        raise ValueError("Paste or enter text to humanize.")
    length_instruction = {
        "Short": "Produce a concise version.",
        "Medium": "Produce a naturally detailed version of roughly the same length.",
        "Detailed": "Produce a more fully developed version while preserving meaning.",
    }[length]
    messages = [
        {
            "role": "system",
            "content": (
                "Rewrite the user's text for natural, readable, fluent writing. "
                "Preserve the original meaning, facts, calculations, citations, technical terms, "
                "and the user's ideas. Improve grammar and flow. Do not add facts or deliberately "
                "introduce errors."
            ),
        },
        {
            "role": "user",
            "content": f"Writing style: {style}\nLength requirement: {length_instruction}\n\n{text}",
        },
    ]
    return answer(messages, temperature=0.7, max_tokens=3000)
