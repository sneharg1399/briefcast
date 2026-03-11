import logging
from schemas import WeatherData, CalendarEvent, NewsArticle
from config import get_settings
from services.openclaw import _SYSTEM_PROMPT, _build_user_payload

log = logging.getLogger(__name__)


async def generate_brief_direct(
    weather: WeatherData | None,
    events: list[CalendarEvent],
    headlines: list[NewsArticle],
) -> str:
    settings = get_settings()
    if not settings.direct_llm_api_key:
        raise ValueError("DIRECT_LLM_API_KEY is not set in .env.")

    user_content = _build_user_payload(weather, events, headlines)
    log.info(
        f"[direct_llm] Calling {settings.direct_llm_model} "
        f"via {settings.direct_llm_base_url}..."
    )

    # Anthropic's API uses /messages -- not OpenAI's /chat/completions
    if "anthropic.com" in settings.direct_llm_base_url:
        import anthropic
        client = anthropic.AsyncAnthropic(api_key=settings.direct_llm_api_key)
        message = await client.messages.create(
            model=settings.direct_llm_model,
            max_tokens=512,
            system=_SYSTEM_PROMPT.strip(),
            messages=[{"role": "user", "content": user_content}],
        )
        brief = message.content[0].text.strip()
    else:
        # OpenAI / Ollama / any OpenAI-compatible provider
        from openai import AsyncOpenAI
        client = AsyncOpenAI(
            api_key=settings.direct_llm_api_key,
            base_url=settings.direct_llm_base_url,
        )
        response = await client.chat.completions.create(
            model=settings.direct_llm_model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT.strip()},
                {"role": "user", "content": user_content},
            ],
            temperature=0.7,
            max_tokens=512,
        )
        brief = response.choices[0].message.content.strip()

    log.info(f"[direct_llm] Received brief ({len(brief)} chars)")
    return brief
