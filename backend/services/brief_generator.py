"""
Brief generator — orchestrates all data services, then calls either:

  Mode "openclaw" (default):
    → OpenClaw Gateway CLI (persistent memory, multi-model, multi-channel).
      OpenClaw also delivers to Telegram automatically if configured.
      Briefcast skips its own Telegram delivery in this mode.

  Mode "direct":
    → Direct LLM API call (stateless, no persistent memory).
      Briefcast handles Telegram delivery itself via telegram_service.

Switch modes via BRIEF_MODE in .env to compare performance and quality.
"""
import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession

from models import BriefHistory
from schemas import BriefResponse, WeatherData, CalendarEvent, NewsArticle
from services.weather import fetch_weather
from services.news import fetch_headlines
from services.calendar_service import fetch_calendar_events
from services.openclaw import generate_brief
from services.direct_llm import generate_brief_direct
from services.telegram_service import send_brief
from config import get_settings

log = logging.getLogger(__name__)


async def _safe(coro, label: str, fallback):
    """Run a coroutine and swallow exceptions, returning a fallback."""
    try:
        return await coro
    except Exception as exc:
        log.warning(f"[briefgen] {label} failed: {exc}")
        return fallback


async def build_and_deliver_brief(
    db: AsyncSession,
    *,
    city: str | None = None,
    include_weather: bool = True,
    include_calendar: bool = True,
    include_news: bool = True,
    deliver: bool = True,
) -> BriefResponse:
    settings = get_settings()

    # ── 1. Fetch all data sources concurrently ────────────────────────────
    weather_task = fetch_weather(city) if include_weather else asyncio.sleep(0)
    calendar_task = fetch_calendar_events() if include_calendar else asyncio.sleep(0)
    news_task = fetch_headlines() if include_news else asyncio.sleep(0)

    weather, events, headlines = await asyncio.gather(
        _safe(weather_task, "weather", None),
        _safe(calendar_task, "calendar", []),
        _safe(news_task, "news", []),
    )

    # asyncio.sleep returns None — normalize
    if not isinstance(weather, WeatherData):
        weather = None
    if not isinstance(events, list):
        events = []
    if not isinstance(headlines, list):
        headlines = []

    # ── 2. Generate brief (OpenClaw or direct LLM) ────────────────────────
    use_openclaw = settings.brief_mode.lower() == "openclaw"
    if use_openclaw:
        full_brief = await generate_brief(weather, events, headlines)
    else:
        full_brief = await generate_brief_direct(weather, events, headlines)

    # ── 3. Persist to database ─────────────────────────────────────────────
    record = BriefHistory(
        weather_summary=weather.model_dump_json() if weather else None,
        calendar_summary=str([e.model_dump() for e in events]),
        news_summary=str([h.model_dump() for h in headlines]),
        full_brief=full_brief,
        delivered=False,
        brief_mode=settings.brief_mode,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    # ── 4. Deliver via Telegram ────────────────────────────────────────────
    # In "openclaw" mode, OpenClaw handles Telegram delivery automatically
    # via its configured Telegram channel — no separate delivery needed here.
    # In "direct" mode, Briefcast delivers via python-telegram-bot.
    delivery_error: str | None = None
    if deliver and not use_openclaw and settings.telegram_bot_token and settings.telegram_chat_id:
        try:
            await send_brief(full_brief)
            record.delivered = True
        except Exception as exc:
            delivery_error = str(exc)
            record.delivery_error = delivery_error
            log.error(f"[briefgen] Telegram delivery failed: {exc}")
        await db.commit()
        await db.refresh(record)

    return BriefResponse(
        id=record.id,
        created_at=record.created_at,
        weather=weather,
        events=events,
        headlines=headlines,
        full_brief=full_brief,
        delivered=record.delivered,
    )
