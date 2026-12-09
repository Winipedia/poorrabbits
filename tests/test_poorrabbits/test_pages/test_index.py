"""Test module."""

import asyncio

import reflex as rx
from reflex.vars import LiteralVar
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.models.post import Post
from poorrabbits.pages import index as index_module
from poorrabbits.pages.index import IndexState, compact_likes, index


def test_compact_likes() -> None:
    """Test function."""
    expression = str(compact_likes(LiteralVar.create(1500)))
    assert 'notation: "compact"' in expression
    assert "maximumFractionDigits: 1" in expression
    assert ".format(1500)" in expression


def test_index() -> None:
    """Test function."""
    assert isinstance(index(), rx.Component)


class TestIndexState:
    """Test class."""

    def test_load_posts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(index_module, "session", db_sessions)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                session.add(post)
                await session.flush()
                session.add(Post(text="Reply", parent_id=post.id))

            state = IndexState(posts=[], _reflex_internal_init=True)  # ty: ignore[unknown-argument]
            await IndexState.load_posts.fn(state)
            assert [post.text for post in state.posts] == ["Post"]

        asyncio.run(check())
