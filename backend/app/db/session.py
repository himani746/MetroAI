from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings

settings = get_settings()

# Pool sizing: 5 base + 10 overflow handles ~15 concurrent DB operations per worker
engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,          # Validates connections before use
    pool_recycle=3600,           # Recycle connections every hour
    echo=settings.debug,         # SQL logging in debug mode only
)

AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,      # Prevents lazy-load errors after commit
    autoflush=False,
    autocommit=False,
)
