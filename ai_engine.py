import time

from openai import APIConnectionError, APIStatusError, OpenAI, RateLimitError

from config import OPENAI_API_KEY, OPENAI_MODEL, validate_openai_config


class AIError(RuntimeError):
    pass


def get_client():
    error = validate_openai_config()
    if error:
        raise AIError(error)
    return OpenAI(api_key=OPENAI_API_KEY, timeout=60)


def chat_completion(messages, stream=False, temperature=0.3, max_tokens=1800):
    client = get_client()
    payload = {
        "model": OPENAI_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    last_error = None
    for attempt in range(3):
        try:
            return client.chat.completions.create(stream=stream, **payload)
        except RateLimitError as exc:
            last_error = exc
            time.sleep(2 ** attempt)
        except APIConnectionError as exc:
            last_error = exc
            time.sleep(1 + attempt)
        except APIStatusError as exc:
            if exc.status_code in (400, 401, 404, 403):
                raise AIError(
                    f"OpenAI rejected the request ({exc.status_code}). "
                    "Check that OPENAI_API_KEY is valid and OPENAI_MODEL is available."
                ) from exc
            last_error = exc
            time.sleep(1 + attempt)
        except Exception as exc:
            raise AIError(f"OpenAI request failed: {exc}") from exc

    raise AIError(f"OpenAI is temporarily unavailable after retries: {last_error}")


def answer(messages, **kwargs):
    response = chat_completion(messages, stream=False, **kwargs)
    return response.choices[0].message.content or ""


def answer_with_images(question: str, image_paths: list[str], additional_prompt: str = ""):
    content = [{"type": "text", "text": question or "Analyze the assignment in these images."}]
    from image_processor import to_data_url

    content.extend(
        {"type": "image_url", "image_url": {"url": to_data_url(path), "detail": "high"}}
        for path in image_paths
    )
    if additional_prompt:
        content.append({"type": "text", "text": additional_prompt})
    messages = [
        {
            "role": "system",
            "content": (
                "You are ASSIGNMATE AI, an accurate academic assistant. "
                "Read all images carefully. If text or a diagram is unclear, say exactly "
                "what needs clarification rather than guessing. Solve the questions, show "
                "reasoning step by step, label the subject, and format equations clearly."
            ),
        },
        {"role": "user", "content": content},
    ]
    return answer(messages, temperature=0.2, max_tokens=2500)
