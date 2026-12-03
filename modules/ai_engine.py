"""AI API integration (FR-07, FR-10, NFR-09).

The OpenAI key is read on the server from the environment and is never sent
to the browser. If no key is set, `ai_available()` is False and the app uses
the built-in engine instead.
"""

SYSTEM_PROMPT = (
    "You are a certified nutritionist. Provide accurate, safe and personalised "
    "diet plans. Always answer with valid JSON only, no extra text."
)


class AIError(RuntimeError):
    """Raised when the AI service cannot produce a plan."""


def ai_available(config) -> bool:
    return bool(config.get("OPENAI_API_KEY"))


def generate_diet_plan(prompt: str, config) -> str:
    """Send the prompt to OpenAI and return the raw response text."""
    try:
        import openai
    except ImportError as exc:
        raise AIError("The 'openai' package is not installed.") from exc

    client = openai.OpenAI(
        api_key=config["OPENAI_API_KEY"],
        timeout=config.get("AI_TIMEOUT_SECONDS", 30),
    )
    try:
        response = client.chat.completions.create(
            model=config.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            max_tokens=4000,
            temperature=0.7,
        )
        return response.choices[0].message.content or ""
    except openai.APIConnectionError as exc:
        raise AIError("Could not connect to the AI service.") from exc
    except openai.AuthenticationError as exc:
        raise AIError("The AI service rejected the API key.") from exc
    except openai.RateLimitError as exc:
        raise AIError("The AI service is busy or out of credit.") from exc
    except openai.APITimeoutError as exc:
        raise AIError("The AI service took too long to respond.") from exc
    except openai.OpenAIError as exc:
        raise AIError(f"The AI service returned an error: {exc}") from exc
