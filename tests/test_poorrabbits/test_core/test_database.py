"""Test module."""

import asyncio
from types import SimpleNamespace

import pytest
from sqlalchemy import select
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.core import database
from poorrabbits.models.post import Post


def test_session(
    monkeypatch: pytest.MonkeyPatch,
    db_sessions: async_sessionmaker[AsyncSession],
) -> None:
    """Test function."""
    monkeypatch.setattr(database, "session_factory", lambda: db_sessions)

    async def rollback() -> None:
        async with database.session() as db:
            db.add(Post(text="Rolled back"))
            await db.flush()
            msg = "rollback"
            raise ValueError(msg)

    async def check() -> None:
        async with database.session() as first:
            first.add(Post(text="Committed"))

        async with database.session() as second:
            assert first is not second

        with pytest.raises(ValueError, match="rollback"):
            await rollback()

        async with db_sessions() as db:
            assert [post.text for post in await db.scalars(select(Post))] == [
                "Committed",
            ]

    asyncio.run(check())


def test_session_factory(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test function."""
    database.session_factory.cache_clear()
    monkeypatch.setattr(
        database.rx.config,
        "get_config",
        lambda: SimpleNamespace(async_db_url="sqlite+aiosqlite://"),
    )
    factory = database.session_factory()
    try:
        assert factory is database.session_factory()
        assert factory.kw["expire_on_commit"] is False
    finally:
        database.session_factory.cache_clear()
        asyncio.run(factory.kw["bind"].dispose())


def test_session_factory_requires_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test function."""
    database.session_factory.cache_clear()
    monkeypatch.setattr(
        database.rx.config,
        "get_config",
        lambda: SimpleNamespace(async_db_url=None),
    )
    with pytest.raises(ValueError, match="async database url must be configured"):
        database.session_factory()
