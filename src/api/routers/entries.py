"""
Entries router — CRUD for journal/meeting entries with async AI processing.
"""
import uuid
from datetime import datetime
from typing import Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query, status
from pydantic import BaseModel
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models.entry import Entry, EntryType, SentimentLabel
from models.action_item import ActionItem
from models.user import User
from services.ai_service import ai_service
from utils.deps import get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class ActionItemOut(BaseModel):
    id: str
    text: str
    assignee: Optional[str]
    due_date: Optional[str]
    is_completed: bool

    class Config:
        from_attributes = True


class EntryCreate(BaseModel):
    title: str
    content: str
    entry_type: EntryType = EntryType.NOTE


class EntryUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    entry_type: Optional[EntryType] = None


class EntryOut(BaseModel):
    id: str
    title: str
    content: str
    entry_type: EntryType
    summary: Optional[str]
    key_topics: Optional[list]
    participants: Optional[list]
    sentiment_score: Optional[float]
    sentiment_label: Optional[SentimentLabel]
    ai_processed: bool
    action_items: list[ActionItemOut]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Background AI processing task
# ---------------------------------------------------------------------------
async def process_entry_ai(entry_id: uuid.UUID, content: str):
    """
    Runs in the background after entry creation:
    1. Extract insights via LLM
    2. Create embedding for semantic search
    3. Persist results back to DB
    """
    from database import AsyncSessionLocal  # Avoid circular import

    async with AsyncSessionLocal() as db:
        try:
            # Fetch fresh entry
            result = await db.execute(select(Entry).where(Entry.id == entry_id))
            entry = result.scalar_one_or_none()
            if not entry:
                return

            # 1. Extract insights
            insights = await ai_service.extract_insights(content)

            entry.summary = insights.get("summary", "")
            entry.key_topics = insights.get("key_topics", [])
            entry.participants = insights.get("participants", [])
            entry.sentiment_score = insights.get("sentiment_score", 0.0)
            entry.sentiment_label = insights.get("sentiment_label", "neutral")
            entry.ai_processed = True

            # 2. Persist action items
            for item in insights.get("action_items", []):
                ai_item = ActionItem(
                    entry_id=entry.id,
                    text=item.get("text", ""),
                    assignee=item.get("assignee"),
                    due_date=item.get("due_date"),
                )
                db.add(ai_item)

            # 3. Create embedding
            embedding = await ai_service.create_embedding(content)
            if embedding:
                entry.embedding = embedding

            await db.commit()
            logger.info("AI processing complete", entry_id=str(entry_id))

        except Exception as e:
            logger.error("AI processing failed", entry_id=str(entry_id), error=str(e))
            await db.rollback()


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post("", response_model=EntryOut, status_code=status.HTTP_201_CREATED)
async def create_entry(
    body: EntryCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new entry. AI analysis runs asynchronously in the background."""
    entry = Entry(
        user_id=current_user.id,
        title=body.title,
        content=body.content,
        entry_type=body.entry_type,
    )
    db.add(entry)
    await db.flush()

    # Schedule AI processing without blocking the response
    background_tasks.add_task(process_entry_ai, entry.id, body.content)

    await db.refresh(entry)
    return _entry_to_out(entry)


@router.get("", response_model=list[EntryOut])
async def list_entries(
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    entry_type: Optional[EntryType] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List entries for the current user, newest first."""
    query = (
        select(Entry)
        .where(Entry.user_id == current_user.id)
        .options(selectinload(Entry.action_items))
        .order_by(desc(Entry.created_at))
        .offset(offset)
        .limit(limit)
    )
    if entry_type:
        query = query.where(Entry.entry_type == entry_type)

    result = await db.execute(query)
    entries = result.scalars().all()
    return [_entry_to_out(e) for e in entries]


@router.get("/{entry_id}", response_model=EntryOut)
async def get_entry(
    entry_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single entry by ID."""
    entry = await _get_owned_entry(entry_id, current_user.id, db)
    return _entry_to_out(entry)


@router.put("/{entry_id}", response_model=EntryOut)
async def update_entry(
    entry_id: uuid.UUID,
    body: EntryUpdate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an entry. If content changed, re-runs AI analysis."""
    entry = await _get_owned_entry(entry_id, current_user.id, db)

    content_changed = body.content and body.content != entry.content

    if body.title is not None:
        entry.title = body.title
    if body.content is not None:
        entry.content = body.content
        entry.ai_processed = False  # Mark for re-processing
    if body.entry_type is not None:
        entry.entry_type = body.entry_type

    await db.flush()

    if content_changed:
        background_tasks.add_task(process_entry_ai, entry.id, entry.content)

    await db.refresh(entry, ["action_items"])
    return _entry_to_out(entry)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(
    entry_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an entry and all its associated action items."""
    entry = await _get_owned_entry(entry_id, current_user.id, db)
    await db.delete(entry)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
async def _get_owned_entry(
    entry_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession
) -> Entry:
    result = await db.execute(
        select(Entry)
        .where(Entry.id == entry_id, Entry.user_id == user_id)
        .options(selectinload(Entry.action_items))
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


def _entry_to_out(entry: Entry) -> EntryOut:
    action_items = []
    if hasattr(entry, "action_items") and entry.action_items:
        action_items = [
            ActionItemOut(
                id=str(ai.id),
                text=ai.text,
                assignee=ai.assignee,
                due_date=str(ai.due_date) if ai.due_date else None,
                is_completed=ai.is_completed,
            )
            for ai in entry.action_items
        ]
    return EntryOut(
        id=str(entry.id),
        title=entry.title,
        content=entry.content,
        entry_type=entry.entry_type,
        summary=entry.summary,
        key_topics=entry.key_topics,
        participants=entry.participants,
        sentiment_score=entry.sentiment_score,
        sentiment_label=entry.sentiment_label,
        ai_processed=entry.ai_processed,
        action_items=action_items,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )
