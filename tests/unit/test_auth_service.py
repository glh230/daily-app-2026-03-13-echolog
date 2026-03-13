"""
Unit tests for the auth service — password hashing and JWT handling.
"""
import pytest
from jose import jwt

# We need to mock settings before importing the service
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../src/api"))

from services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from config import settings


class TestPasswordHashing:
    def test_hash_differs_from_plain(self):
        hashed = hash_password("mysecret123")
        assert hashed != "mysecret123"

    def test_verify_correct_password(self):
        hashed = hash_password("correct_horse_battery_staple")
        assert verify_password("correct_horse_battery_staple", hashed) is True

    def test_reject_wrong_password(self):
        hashed = hash_password("correct_horse_battery_staple")
        assert verify_password("wrong_password", hashed) is False

    def test_different_hashes_for_same_password(self):
        # bcrypt generates a new salt each time
        h1 = hash_password("same_password")
        h2 = hash_password("same_password")
        assert h1 != h2


class TestJWT:
    def test_create_and_decode_token(self):
        token = create_access_token("user-123")
        subject = decode_access_token(token)
        assert subject == "user-123"

    def test_tampered_token_returns_none(self):
        token = create_access_token("user-abc")
        tampered = token[:-5] + "XXXXX"
        assert decode_access_token(tampered) is None

    def test_invalid_token_returns_none(self):
        assert decode_access_token("not.a.valid.jwt") is None

    def test_token_has_correct_structure(self):
        token = create_access_token("user-xyz")
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        assert payload["sub"] == "user-xyz"
        assert "exp" in payload
        assert "iat" in payload
