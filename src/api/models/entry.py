"""
Entry ORM model — the core entity of EchoLog.
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    String, Text, DateTime, Float, Enum, ForeignKey, func, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from database import Base


class EntryType(str, PyEnum):
    MEETING = "meeting"
    JOURNAL = "journal"
    NOTE = "note"
    VOICE = "voice"


class SentimentLabel(str, PyEnum):
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"


class Entry(Base):
    __tablename__ = "entries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    entry_type: Mapped[EntryType] = mapped_column(
        Enum(EntryType, name="entry_type"), default=EntryType.NOTE
    )

    # AI-generated fields
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    key_topics: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    participants: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    sentiment_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sentiment_label: Mapped[Optional[SentimentLabel]] = mapped_column(
        Enum(SentimentLabel, name="sentiment_label"), nullable=True
    )
    ai_processed: Mapped[bool] = mapped_column(default=False)

    # Semantic search embedding (1536 dims for text-embedding-3-small)
    embedding: Mapped[Optional[list]] = mapped_column(Vector(1536), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="entries")  # noqa: F821
    action_items: Mapped[list["ActionItem"]] = relationship(  # noqa: F821
        "ActionItem", back_populates="entry", cascade="all, delete-orphan"
    )

    __table_args__ = (
        # Index for fast user+date queries
        Index("ix_entries_user_created", "user_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Entry id={self.id} title={self.title[:30]}>"
