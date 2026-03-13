"""
AI service — handles LLM calls for insight extraction and embeddings.
Supports OpenAI GPT-4o-mini and Ollama (local fallback).
"""
import json
import re
from typing import Optional

import httpx
import structlog
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings

logger = structlog.get_logger(__name__)


EXTRACTION_PROMPT = """You are an expert meeting analyst. Analyse the following text and extract structured information.

TEXT:
{content}

Return ONLY valid JSON with this exact schema (no markdown fences):
{{
  "summary": "2-3 sentence summary",
  "key_topics": ["topic1", "topic2"],
  "participants": ["name1", "name2"],
  "action_items": [
    {{
      "text": "action description",
      "assignee": "person name or null",
      "due_date": "YYYY-MM-DD or null"
    }}
  ],
  "sentiment_score": 0.0,
  "sentiment_label": "very_positive|positive|neutral|negative|very_negative"
}}

sentiment_score is a float from -1.0 (very negative) to 1.0 (very positive).
If participants or action items are not found, use empty arrays.
"""


class AIService:
    """
    Unified AI service. Switches between OpenAI and Ollama based on config.
    All calls are retried up to 3 times with exponential backoff.
    """

    def __init__(self):
        if settings.is_openai:
            self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        else:
            self._client = None  # Ollama uses httpx directly

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def extract_insights(self, content: str) -> dict:
        """
        Extract action items, summary, topics, participants, and sentiment
        from raw entry text. Returns a dict matching EXTRACTION_PROMPT schema.
        """
        prompt = EXTRACTION_PROMPT.format(content=content[:8000])  # Truncate to ~8k chars

        try:
            if settings.is_openai:
                response = await self._client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=1000,
                )
                raw = response.choices[0].message.content
            else:
                raw = await self._ollama_chat(prompt)

            return self._parse_json_response(raw)

        except Exception as e:
            logger.error("AI extraction failed", error=str(e))
            return self._fallback_response()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def create_embedding(self, text: str) -> Optional[list[float]]:
        """
        Generate a 1536-dim embedding vector for semantic search.
        Returns None if the AI provider doesn't support embeddings.
        """
        if not settings.is_openai:
            # Ollama embedding support depends on model; skip for now
            logger.warning("Embeddings only supported with OpenAI provider")
            return None

        try:
            response = await self._client.embeddings.create(
                model="text-embedding-3-small",
                input=text[:8000],
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error("Embedding creation failed", error=str(e))
            return None

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    async def _ollama_chat(self, prompt: str) -> str:
        """Send a prompt to the local Ollama API."""
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                },
            )
            resp.raise_for_status()
            return resp.json().get("response", "{}")

    @staticmethod
    def _parse_json_response(raw: str) -> dict:
        """
        Safely parse the LLM JSON response.
        Strips markdown code fences if present.
        """
        # Strip possible markdown fences
        cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("Could not parse AI JSON response", raw=raw[:200])
            return AIService._fallback_response()

    @staticmethod
    def _fallback_response() -> dict:
        return {
            "summary": "",
            "key_topics": [],
            "participants": [],
            "action_items": [],
            "sentiment_score": 0.0,
            "sentiment_label": "neutral",
        }


# Singleton — import this in routers
ai_service = AIService()
