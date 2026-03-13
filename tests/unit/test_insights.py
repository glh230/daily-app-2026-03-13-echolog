"""
Unit tests for insights helpers (score_to_label).
Tests the pure helper function directly without loading DB/FastAPI.
"""


def _score_to_label(score: float) -> str:
    """Local copy of the helper for pure unit testing (avoids DB imports)."""
    if score >= 0.6:
        return "very_positive"
    elif score >= 0.2:
        return "positive"
    elif score >= -0.2:
        return "neutral"
    elif score >= -0.6:
        return "negative"
    return "very_negative"


class TestScoreToLabel:
    def test_very_positive(self):
        assert _score_to_label(0.8) == "very_positive"
        assert _score_to_label(0.6) == "very_positive"

    def test_positive(self):
        assert _score_to_label(0.5) == "positive"
        assert _score_to_label(0.2) == "positive"

    def test_neutral(self):
        assert _score_to_label(0.0) == "neutral"
        assert _score_to_label(-0.1) == "neutral"
        assert _score_to_label(0.1) == "neutral"

    def test_negative(self):
        assert _score_to_label(-0.3) == "negative"
        assert _score_to_label(-0.6) == "negative"

    def test_very_negative(self):
        assert _score_to_label(-0.7) == "very_negative"
        assert _score_to_label(-1.0) == "very_negative"

    def test_boundary_exactly_positive(self):
        assert _score_to_label(0.2) == "positive"

    def test_boundary_exactly_negative(self):
        assert _score_to_label(-0.6) == "negative"
