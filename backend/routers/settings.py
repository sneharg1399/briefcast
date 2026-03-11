"""
Settings router — read & update schedule configuration at runtime.
"""
from fastapi import APIRouter, HTTPException
from schemas import ScheduleSettings, ScheduleSettingsResponse
from config import get_settings
from scheduler import update_schedule

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/", response_model=ScheduleSettingsResponse, summary="Get current settings")
async def read_settings():
    s = get_settings()
    return ScheduleSettingsResponse(
        brief_hour=s.brief_hour,
        brief_minute=s.brief_minute,
        brief_timezone=s.brief_timezone,
        telegram_chat_id=s.telegram_chat_id,
        default_city=s.default_city,
        news_country=s.news_country,
        weather_units=s.weather_units,
    )


@router.put("/schedule", response_model=ScheduleSettingsResponse, summary="Update schedule time")
async def update_schedule_settings(payload: ScheduleSettings):
    """
    Hot-updates the APScheduler job and returns the new effective settings.
    Note: this does NOT persist to .env — add persistence logic if needed.
    """
    try:
        update_schedule(payload.brief_hour, payload.brief_minute, payload.brief_timezone)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return payload
