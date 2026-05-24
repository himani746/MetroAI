from datetime import datetime

from pydantic import EmailStr, Field

from app.models.user import UserRole
from app.schemas.base import AppSchema


class UserCreate(AppSchema):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.commuter


class UserUpdate(AppSchema):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    is_active: bool | None = None


class UserResponse(AppSchema):
    id: int
    name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
