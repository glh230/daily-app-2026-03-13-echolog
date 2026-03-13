"""
Search router — semantic search over entries using pgvector cosine similarity.
Falls back to full-text ILIKE search if embeddings are unavailable.
"""
import structlog
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.entry import Entry
from models.user import User
from services.ai_service import ai_service
from utils.deps import get_current_user

logger = structlog.get_logger(__name__)
router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    limit: int = 10
    use_semantic: bool = True


class SearchResult(BaseModel):
    id: str
    title: str
    summary: str | None
    score: float
    created_at: str


@router.post("", response_model=list[SearchResult])
async def semantic_search(
    body: SearchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Search entries semantically (cosine similarity on embeddings) with
    automatic fallback to keyword search if embeddings aren't available.
    """
    if body.use_semantic:
        embedding = await ai_service.create_embedding(body.query)
        if embedding:
            return await _vector_search(embedding, current_user.id, body.limit, db)

    # Fallback: keyword search
    return await _keyword_search(body.query, current_user.id, body.limit, db)


async def _vector_search(
    embedding: list[float], user_id, limit: int, db: AsyncSession
) -> list[SearchResult]:
    """Cosine similarity search using pgvector <=> operator."""
    # pgvector cosine distance: 0 = identical, 2 = opposite
    sql = text("""
        SELECT id, title, summary, created_at,
               1 - (embedding <=> CAST(:embedding AS vector)) AS score
        FROM entries
        WHERE user_id = :user_id
          AND embedding IS NOT NULL
        ORDER BY embedding <=> CAST(:embedding AS vector)
        LIMIT :limit
    """)
    result = await db.execute(
        sql,
        {"embedding": str(embedding), "user_id": str(user_id), "limit": limit},
    )
    rows = result.fetchall()
    return [
        SearchResult(id=str(r.id), title=r.title, summary=r.summary,
                     score=float(r.score), created_at=r.created_at.isoformat())
        for r in rows
    ]


async def _keyword_search(
    query: str, user_id, limit: int, db: AsyncSession
) -> list[SearchResult]:
    """Simple ILIKE keyword search fallback."""
    pattern = f"%{query}%"
    result = await db.execute(
        select(Entry)
        .where(
            Entry.user_id == user_id,
            (Entry.title.ilike(pattern)) | (Entry.content.ilike(pattern)),
        )
        .limit(limit)
    )
    entries = result.scalars().all()
    return [
        SearchResult(
            id=str(e.id),
            title=e.title,
            summary=e.summary,
            score=1.0,  # No score for keyword search
            created_at=e.created_at.isoformat(),
        )
        for e in entries
    ]
