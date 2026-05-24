from pydantic import EmailStr, Field

from app.models.user import UserRole
from app.schemas.base import AppSchema


class LoginRequest(AppSchema):
    email: EmailStr
    password: str = Field(min_length=6)


class TokenResponse(AppSchema):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    user_id: int
    name: str


class RefreshRequest(AppSchema):
    refresh_token: str


class AccessTokenResponse(AppSchema):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(AppSchema):
    """Decoded JWT claims — used internally by auth dependencies."""
    sub: str       # user_id as string
    role: str
    type: str
