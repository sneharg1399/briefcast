from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float
from sqlalchemy.sql import func
from database import Base


class BriefHistory(Base):
    """Stores every generated morning brief."""
    __tablename__ = "brief_history"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    weather_summary = Column(Text, nullable=True)
    calendar_summary = Column(Text, nullable=True)
    news_summary = Column(Text, nullable=True)
    full_brief = Column(Text, nullable=False)
    delivered = Column(Boolean, default=False)
    delivery_error = Column(String(512), nullable=True)
    brief_mode = Column(String(32), default="openclaw")  # "openclaw" | "direct"


class AppSettings(Base):
    """Persisted user-configurable settings (overrides .env at runtime)."""
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(128), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
