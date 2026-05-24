from typing import AsyncGenerator

import redis.asyncio as aioredis
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_access_token
from app.db.session import AsyncSessionFactory
from app.models.user import User, UserRole
from app.repositories.user_repo import UserRepository

settings = get_settings()
_bearer = HTTPBearer(auto_error=False)

# ── Database ──────────────────────────────────────────────────────────────────

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yields an async DB session and guarantees cleanup after the request."""
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# ── Redis ─────────────────────────────────────────────────────────────────────

_redis_pool: aioredis.Redis | None = None


async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    """Yields a Redis client from the shared connection pool."""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    yield _redis_pool


# ── Authentication ────────────────────────────────────────────────────────────

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Extracts and validates the Bearer token, then loads the user from DB.
    Raises UnauthorizedException on any failure — never leaks token details.
    """
    if not credentials:
        raise UnauthorizedException("Authorization header missing")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise UnauthorizedException("Invalid or expired token")

    user = await UserRepository(db).get(user_id)
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return user


# ── Role Guards ───────────────────────────────────────────────────────────────

async def require_operator(current_user: User = Depends(get_current_user)) -> User:
    """Allows admin and operator roles. Blocks commuters."""
    if current_user.role not in (UserRole.admin, UserRole.operator):
        raise ForbiddenException("Operator or admin access required")
    return current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Allows admin role only."""
    if current_user.role != UserRole.admin:
        raise ForbiddenException("Admin access required")
    return current_user
