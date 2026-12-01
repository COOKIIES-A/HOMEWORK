from ai_engine import answer, answer_with_images


def solve_text(question: str):
    if not question.strip():
        raise ValueError("Enter a question to solve.")
    messages = [
        {
            "role": "system",
            "content": (
                "You are ASSIGNMATE AI. Identify the subject, solve carefully, explain "
                "step by step, show formulas and calculations, and clearly distinguish "
                "given facts, assumptions, and final answers."
            ),
        },
        {"role": "user", "content": question},
    ]
    return answer(messages, temperature=0.2, max_tokens=2200)


def solve_images(question: str, image_paths: list[str]):
    if not image_paths:
        raise ValueError("Upload at least one image.")
    return answer_with_images(question, image_paths)
