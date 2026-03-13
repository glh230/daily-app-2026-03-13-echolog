"""
Digest router — weekly summary of open tasks and themes.
"""
from datetime import datetime, timedelta, timezone

import structlog
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.entry import Entry
from models.action_item import ActionItem
from models.user import User
from utils.deps import get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter()


class DigestResponse(BaseModel):
    period_start: str
    period_end: str
    total_entries: int
    avg_sentiment: float
    top_topics: list[str]
    open_actions: int
    open_action_list: list[str]
    summary: str


@router.get("/preview", response_model=DigestResponse)
async def preview_digest(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Preview this week's digest for the current user.
    Returns aggregated stats without sending any email.
    """
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    # Entries this week
    entries_result = await db.execute(
        select(Entry).where(
            and_(
                Entry.user_id == current_user.id,
                Entry.created_at >= week_ago,
                Entry.ai_processed == True,  # noqa: E712
            )
        )
    )
    entries = entries_result.scalars().all()

    # Open action items
    actions_result = await db.execute(
        select(ActionItem)
        .join(Entry, ActionItem.entry_id == Entry.id)
        .where(
            Entry.user_id == current_user.id,
            ActionItem.is_completed == False,  # noqa: E712
        )
    )
    open_actions = actions_result.scalars().all()

    # Aggregate topics
    all_topics: dict[str, int] = {}
    sentiment_scores = []
    for entry in entries:
        if entry.sentiment_score is not None:
            sentiment_scores.append(entry.sentiment_score)
        for topic in (entry.key_topics or []):
            all_topics[topic] = all_topics.get(topic, 0) + 1

    top_topics = sorted(all_topics, key=lambda t: all_topics[t], reverse=True)[:5]
    avg_sentiment = (sum(sentiment_scores) / len(sentiment_scores)) if sentiment_scores else 0.0

    # Simple digest summary
    summary = (
        f"You had {len(entries)} entries this week "
        f"with an average sentiment of {avg_sentiment:+.2f}. "
        f"You have {len(open_actions)} open action items."
    )

    return DigestResponse(
        period_start=week_ago.date().isoformat(),
        period_end=now.date().isoformat(),
        total_entries=len(entries),
        avg_sentiment=round(avg_sentiment, 3),
        top_topics=top_topics,
        open_actions=len(open_actions),
        open_action_list=[a.text for a in open_actions[:10]],
        summary=summary,
    )
