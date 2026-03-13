"""
Insights router — sentiment timeline and open action items dashboard.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

import structlog
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.entry import Entry
from models.action_item import ActionItem
from models.user import User
from utils.deps import get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter()


class SentimentPoint(BaseModel):
    date: str
    avg_score: float
    entry_count: int
    label: str


class ActionItemOut(BaseModel):
    id: str
    entry_id: str
    entry_title: str
    text: str
    assignee: Optional[str]
    due_date: Optional[str]
    is_completed: bool
    entry_date: str


@router.get("/sentiment", response_model=list[SentimentPoint])
async def sentiment_timeline(
    days: int = Query(30, ge=7, le=365),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Returns daily average sentiment scores for the past N days.
    Useful for rendering a mood timeline chart on the dashboard.
    """
    since = datetime.now(timezone.utc) - timedelta(days=days)

    # Aggregate by date using PostgreSQL's date_trunc
    sql_result = await db.execute(
        select(
            func.date_trunc("day", Entry.created_at).label("day"),
            func.avg(Entry.sentiment_score).label("avg_score"),
            func.count(Entry.id).label("entry_count"),
        )
        .where(
            and_(
                Entry.user_id == current_user.id,
                Entry.sentiment_score.is_not(None),
                Entry.created_at >= since,
            )
        )
        .group_by("day")
        .order_by("day")
    )
    rows = sql_result.fetchall()

    return [
        SentimentPoint(
            date=row.day.date().isoformat(),
            avg_score=round(float(row.avg_score), 3),
            entry_count=row.entry_count,
            label=_score_to_label(float(row.avg_score)),
        )
        for row in rows
    ]


@router.get("/actions", response_model=list[ActionItemOut])
async def get_action_items(
    completed: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all action items for the user, with parent entry info."""
    result = await db.execute(
        select(ActionItem, Entry.title, Entry.created_at)
        .join(Entry, ActionItem.entry_id == Entry.id)
        .where(
            Entry.user_id == current_user.id,
            ActionItem.is_completed == completed,
        )
        .order_by(Entry.created_at.desc())
    )
    rows = result.fetchall()

    return [
        ActionItemOut(
            id=str(row[0].id),
            entry_id=str(row[0].entry_id),
            entry_title=row[1],
            text=row[0].text,
            assignee=row[0].assignee,
            due_date=str(row[0].due_date) if row[0].due_date else None,
            is_completed=row[0].is_completed,
            entry_date=row[2].isoformat(),
        )
        for row in rows
    ]


@router.patch("/actions/{action_id}/complete", status_code=200)
async def mark_action_complete(
    action_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Toggle an action item's completion status."""
    import uuid
    from fastapi import HTTPException

    try:
        aid = uuid.UUID(action_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid action ID")

    result = await db.execute(
        select(ActionItem)
        .join(Entry, ActionItem.entry_id == Entry.id)
        .where(ActionItem.id == aid, Entry.user_id == current_user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Action item not found")

    item.is_completed = not item.is_completed
    return {"id": str(item.id), "is_completed": item.is_completed}


def _score_to_label(score: float) -> str:
    if score >= 0.6:
        return "very_positive"
    elif score >= 0.2:
        return "positive"
    elif score >= -0.2:
        return "neutral"
    elif score >= -0.6:
        return "negative"
    return "very_negative"
