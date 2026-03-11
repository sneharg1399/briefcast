"""
Briefcast — FastAPI application entry point.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from scheduler import start_scheduler, stop_scheduler
from routers.brief import router as brief_router
from routers.settings import router as settings_router
from config import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)
log = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────
    log.info("Starting Briefcast…")
    await init_db()
    start_scheduler()
    yield
    # ── Shutdown ─────────────────────────────────────────────────────────
    stop_scheduler()
    log.info("Briefcast stopped.")


app = FastAPI(
    title="Briefcast API",
    description=(
        "Daily AI-powered morning brief — weather, calendar events, "
        "and top headlines, summarised by OpenClaw and delivered via Telegram."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(brief_router)
app.include_router(settings_router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "app": settings.app_name}
