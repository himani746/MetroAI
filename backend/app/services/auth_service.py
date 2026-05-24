from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.repositories.user_repo import UserRepository
from app.schemas.auth import AccessTokenResponse, LoginRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse


class AuthService:

    def __init__(self, session: AsyncSession) -> None:
        self._repo = UserRepository(session)

    async def login(self, payload: LoginRequest) -> tuple[TokenResponse, str]:
        """
        Validates credentials and returns (access_token_response, refresh_token).
        Refresh token is returned separately so the route can set it as httpOnly cookie.
        """
        user = await self._repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedException("Account is disabled")

        access_token = create_access_token(user.id, user.role.value)
        refresh_token = create_refresh_token(user.id)

        return (
            TokenResponse(
                access_token=access_token,
                role=user.role,
                user_id=user.id,
                name=user.name,
            ),
            refresh_token,
        )

    async def refresh(self, refresh_token: str) -> AccessTokenResponse:
        """Issues a new access token from a valid refresh token."""
        from jose import JWTError
        try:
            payload = decode_refresh_token(refresh_token)
        except JWTError:
            raise UnauthorizedException("Invalid or expired refresh token")

        user = await self._repo.get_or_raise(int(payload["sub"]))
        if not user.is_active:
            raise UnauthorizedException("Account is disabled")

        return AccessTokenResponse(
            access_token=create_access_token(user.id, user.role.value)
        )

    async def register(self, payload: UserCreate) -> UserResponse:
        """Creates a new user. Raises ConflictException if email already exists."""
        if await self._repo.email_exists(payload.email):
            raise ConflictException("Email already registered")

        user = await self._repo.create(
            name=payload.name,
            email=payload.email,
            password_hash=hash_password(payload.password),
            role=payload.role,
        )
        return UserResponse.model_validate(user)

    async def get_user_by_id(self, user_id: int) -> UserResponse:
        user = await self._repo.get_or_raise(user_id)
        return UserResponse.model_validate(user)
