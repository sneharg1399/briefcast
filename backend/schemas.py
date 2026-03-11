from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ── Weather ──────────────────────────────────────────────────────────────────
class WeatherData(BaseModel):
    city: str
    temperature: float
    feels_like: float
    description: str
    humidity: int
    wind_speed: float
    icon: str


# ── Calendar ─────────────────────────────────────────────────────────────────
class CalendarEvent(BaseModel):
    title: str
    start_time: str
    end_time: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None


# ── News ─────────────────────────────────────────────────────────────────────
class NewsArticle(BaseModel):
    title: str
    source: str
    url: str
    published_at: Optional[str] = None


# ── Brief ─────────────────────────────────────────────────────────────────────
class BriefRequest(BaseModel):
    city: Optional[str] = None
    include_weather: bool = True
    include_calendar: bool = True
    include_news: bool = True


class BriefResponse(BaseModel):
    id: int
    created_at: datetime
    weather: Optional[WeatherData] = None
    events: Optional[List[CalendarEvent]] = None
    headlines: Optional[List[NewsArticle]] = None
    full_brief: str
    delivered: bool

    class Config:
        from_attributes = True


class BriefHistoryItem(BaseModel):
    id: int
    created_at: datetime
    full_brief: str
    delivered: bool
    delivery_error: Optional[str] = None

    class Config:
        from_attributes = True


# ── Settings ──────────────────────────────────────────────────────────────────
class ScheduleSettings(BaseModel):
    brief_hour: int = Field(ge=0, le=23)
    brief_minute: int = Field(ge=0, le=59)
    brief_timezone: str
    telegram_chat_id: str
    default_city: str
    news_country: str
    weather_units: str


class ScheduleSettingsResponse(ScheduleSettings):
    pass
