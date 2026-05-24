"""
First-time deployment setup script.
Run this once after `alembic upgrade head` to create the admin user.

Usage (inside the container):
    docker compose exec api python seed_admin.py

Or with custom credentials via env vars:
    ADMIN_EMAIL=you@example.com ADMIN_PASSWORD=yourpassword docker compose exec api python seed_admin.py
"""
import asyncio
import os
import sys

from sqlalchemy import select


async def main() -> None:
    from app.core.security import hash_password
    from app.db.session import AsyncSessionFactory
    from app.models.user import User, UserRole

    email = os.environ.get("ADMIN_EMAIL", "admin@kochimetro.com")
    password = os.environ.get("ADMIN_PASSWORD", "Admin@Metro2025!")
    name = os.environ.get("ADMIN_NAME", "Admin")

    async with AsyncSessionFactory() as session:
        existing = await session.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            print(f"Admin user '{email}' already exists — skipping.")
            return

        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
            is_active=True,
        )
        session.add(user)
        await session.commit()
        print(f"Admin user created: {email}")
        print("Change the password after first login.")


if __name__ == "__main__":
    asyncio.run(main())
