"""
APScheduler-based daily brief scheduler.
The scheduler is started in the FastAPI lifespan and fires every day
at the configured hour:minute in the configured timezone.
"""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from database import AsyncSessionLocal
from services.brief_generator import build_and_deliver_brief
from config import get_settings

log = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


async def _daily_brief_job():
    settings = get_settings()
    log.info("[scheduler] Running daily morning brief…")
    async with AsyncSessionLocal() as db:
        try:
            brief = await build_and_deliver_brief(db, deliver=True)
            log.info(f"[scheduler] Brief #{brief.id} generated. Delivered={brief.delivered}")
        except Exception as exc:
            log.error(f"[scheduler] Daily brief failed: {exc}", exc_info=True)


def start_scheduler():
    settings = get_settings()
    scheduler.add_job(
        _daily_brief_job,
        trigger=CronTrigger(
            hour=settings.brief_hour,
            minute=settings.brief_minute,
            timezone=settings.brief_timezone,
        ),
        id="daily_morning_brief",
        replace_existing=True,
        misfire_grace_time=300,  # 5-minute window if server was briefly down
    )
    scheduler.start()
    log.info(
        f"[scheduler] Daily brief scheduled at "
        f"{settings.brief_hour:02d}:{settings.brief_minute:02d} "
        f"{settings.brief_timezone}"
    )


def update_schedule(hour: int, minute: int, timezone: str):
    """Hot-update the schedule without restarting the server."""
    scheduler.reschedule_job(
        "daily_morning_brief",
        trigger=CronTrigger(hour=hour, minute=minute, timezone=timezone),
    )
    log.info(f"[scheduler] Schedule updated → {hour:02d}:{minute:02d} {timezone}")


def stop_scheduler():
    scheduler.shutdown(wait=False)
