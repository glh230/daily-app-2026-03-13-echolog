"""
Unit tests for AI service — parsing and fallback behaviour.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src/api"))

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from services.ai_service import AIService


class TestParseJsonResponse:
    def test_parses_valid_json(self):
        raw = '{"summary": "Test", "key_topics": [], "participants": [], "action_items": [], "sentiment_score": 0.5, "sentiment_label": "positive"}'
        result = AIService._parse_json_response(raw)
        assert result["summary"] == "Test"
        assert result["sentiment_score"] == 0.5

    def test_strips_markdown_fences(self):
        raw = '```json\n{"summary": "Hello", "key_topics": [], "participants": [], "action_items": [], "sentiment_score": 0.0, "sentiment_label": "neutral"}\n```'
        result = AIService._parse_json_response(raw)
        assert result["summary"] == "Hello"

    def test_falls_back_on_invalid_json(self):
        result = AIService._parse_json_response("not valid json at all")
        assert result["summary"] == ""
        assert result["action_items"] == []
        assert result["sentiment_label"] == "neutral"

    def test_fallback_response_structure(self):
        result = AIService._fallback_response()
        assert "summary" in result
        assert "key_topics" in result
        assert "action_items" in result
        assert "sentiment_score" in result
        assert result["sentiment_score"] == 0.0


class TestAIServiceExtraction:
    @pytest.mark.asyncio
    async def test_extract_insights_openai_success(self):
        """Test that extract_insights correctly processes a valid OpenAI response."""
        service = AIService.__new__(AIService)
        service._client = AsyncMock()

        mock_message = MagicMock()
        mock_message.content = '{"summary": "Great meeting", "key_topics": ["roadmap"], "participants": ["Alice", "Bob"], "action_items": [{"text": "Write docs", "assignee": "Alice", "due_date": null}], "sentiment_score": 0.7, "sentiment_label": "positive"}'

        mock_choice = MagicMock()
        mock_choice.message = mock_message

        mock_response = MagicMock()
        mock_response.choices = [mock_choice]

        service._client.chat.completions.create = AsyncMock(return_value=mock_response)

        with patch("services.ai_service.settings") as mock_settings:
            mock_settings.is_openai = True
            mock_settings.openai_model = "gpt-4o-mini"
            result = await service.extract_insights("Test meeting content")

        assert result["summary"] == "Great meeting"
        assert "Alice" in result["participants"]
        assert len(result["action_items"]) == 1
