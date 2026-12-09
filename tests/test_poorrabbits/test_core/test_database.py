"""Test module."""

import asyncio
from types import SimpleNamespace

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.core import database


def test_session(
    monkeypatch: pytest.MonkeyPatch,
    db_sessions: async_sessionmaker[AsyncSession],
) -> None:
    """Test function."""
    monkeypatch.setattr(database, "session_factory", lambda: db_sessions)
    first = database.session()
    second = database.session()

    assert first is not second
    assert isinstance(first, AsyncSession)
    asyncio.run(first.close())
    asyncio.run(second.close())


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
