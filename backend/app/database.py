from sqlmodel import create_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession as SQLAlchemyAsyncSession
from typing import AsyncGenerator
from contextlib import asynccontextmanager
from fastapi import FastAPI
import os
from .config import settings
from urllib.parse import urlparse, parse_qs, urlencode

# Database setup
DATABASE_URL = settings.database_url

# Import necessary modules
from sqlmodel import Session
from typing import Generator

# Handle asyncpg URL conversion
def convert_postgresql_url_for_asyncpg(original_url):
    """Convert a PostgreSQL URL to asyncpg compatible format."""
    if not original_url.startswith("postgresql://"):
        return original_url

    parsed = urlparse(original_url)

    # asyncpg has different SSL parameter handling
    query_params = parse_qs(parsed.query)

    # Remove parameters that asyncpg doesn't support
    supported_params = {}
    for key, value_list in query_params.items():
        if key.lower() not in ['channel_binding']:
            # Take the first value if there are multiple
            supported_params[key] = value_list[0] if value_list else ''

    # Reconstruct query string with supported parameters
    new_query = urlencode(supported_params, doseq=False)

    # Replace postgresql:// with postgresql+asyncpg:// and rebuild URL
    async_url = f"postgresql+asyncpg://{parsed.netloc}{parsed.path}"
    if new_query:
        async_url += f"?{new_query}"

    return async_url

# Create engines for both sync and async operations
if DATABASE_URL.startswith("sqlite"):
    # For SQLite, we need to handle it differently
    engine = create_engine(DATABASE_URL, echo=True)
    async_engine = None  # Not used for SQLite

    # For compatibility with async operations, we'll use a sync engine
    # but the application will work for basic operations
    def get_session() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
        # For SQLite, we'll use a workaround by creating a session from sync engine
        # This is not ideal but maintains compatibility
        with Session(engine) as session:
            # We'll yield a session but this is not a true async session
            # For production with SQLite, you'd want to handle this differently
            yield session
else:
    # For PostgreSQL, create both sync and async engines
    # Sync engine for startup operations (table creation)
    sync_db_url = DATABASE_URL.replace("?sslmode=require&channel_binding=require", "").replace("&channel_binding=require", "")
    # Use psycopg (v3) driver for sync connections
    if sync_db_url.startswith("postgresql://"):
        sync_db_url = sync_db_url.replace("postgresql://", "postgresql+psycopg://", 1)
    engine = create_engine(sync_db_url, echo=True)

    # Async engine for async operations
    async_db_url = convert_postgresql_url_for_asyncpg(DATABASE_URL)
    async_engine = create_async_engine(async_db_url, echo=True)

    def get_session() -> Generator[Session, None, None]:
        with Session(engine) as session:
            yield session

    async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
        async with AsyncSession(async_engine) as session:
            yield session

# Export the sync engine for use in main.py for table creation
__all__ = ["engine", "get_session", "get_async_session"]