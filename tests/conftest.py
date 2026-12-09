"""Shared test fixtures."""

import asyncio
lazy from collections.abc import Iterator

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from poorrabbits.models.post import Post


@pytest.fixture
def db_sessions() -> Iterator[async_sessionmaker[AsyncSession]]:
    """Provide sessions for an in-memory database."""
    engine = create_async_engine("sqlite+aiosqlite://")

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Post.metadata.create_all)

    asyncio.run(create_tables())
    yield async_sessionmaker(engine, expire_on_commit=False)
    asyncio.run(engine.dispose())
