"""
Brief API router — generate, retrieve history, trigger manually.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from database import get_db
from schemas import BriefRequest, BriefResponse, BriefHistoryItem
from services.brief_generator import build_and_deliver_brief
from models import BriefHistory

router = APIRouter(prefix="/api/brief", tags=["brief"])


@router.post("/generate", response_model=BriefResponse, summary="Generate & deliver a brief now")
async def generate_brief(
    req: BriefRequest,
    db: AsyncSession = Depends(get_db),
):
    """Manually trigger a brief generation and Telegram delivery."""
    try:
        return await build_and_deliver_brief(
            db,
            city=req.city,
            include_weather=req.include_weather,
            include_calendar=req.include_calendar,
            include_news=req.include_news,
            deliver=True,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.post("/preview", response_model=BriefResponse, summary="Preview without delivering")
async def preview_brief(
    req: BriefRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate a brief but do NOT send it to Telegram (for UI preview)."""
    try:
        return await build_and_deliver_brief(
            db,
            city=req.city,
            include_weather=req.include_weather,
            include_calendar=req.include_calendar,
            include_news=req.include_news,
            deliver=False,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.get("/history", response_model=list[BriefHistoryItem], summary="Recent brief history")
async def get_history(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(BriefHistory).order_by(desc(BriefHistory.created_at)).limit(limit)
    )
    return result.scalars().all()


@router.get("/history/{brief_id}", response_model=BriefHistoryItem, summary="Fetch one brief")
async def get_brief(brief_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BriefHistory).where(BriefHistory.id == brief_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="Brief not found")
    return record
