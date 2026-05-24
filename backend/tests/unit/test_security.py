import pytest
from jose import JWTError

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)


def test_password_hash_and_verify():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_round_trip():
    token = create_access_token(user_id=42, role="admin")
    payload = decode_access_token(token)
    assert payload["sub"] == "42"
    assert payload["role"] == "admin"
    assert payload["type"] == "access"


def test_refresh_token_round_trip():
    token = create_refresh_token(user_id=7)
    payload = decode_refresh_token(token)
    assert payload["sub"] == "7"
    assert payload["type"] == "refresh"


def test_access_token_rejected_as_refresh():
    token = create_access_token(user_id=1, role="commuter")
    with pytest.raises(JWTError):
        decode_refresh_token(token)


def test_refresh_token_rejected_as_access():
    token = create_refresh_token(user_id=1)
    with pytest.raises(JWTError):
        decode_access_token(token)
