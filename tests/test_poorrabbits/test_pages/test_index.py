"""Test module."""

import asyncio

import reflex as rx
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.components.post import PostCardState
from poorrabbits.models import post as post_module
from poorrabbits.models.post import Post
from poorrabbits.pages import index as index_module
from poorrabbits.pages.index import IndexState, index


def test_index() -> None:
    """Test function."""
    page = index()
    assert isinstance(page, rx.Component)
    assert f"{PostCardState.get_full_name()}.like_post" in str(page)


class TestIndexState:
    """Test class."""

    def test_load_posts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(index_module, "session", db_sessions.begin)
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                session.add(post)
                await session.flush()
                session.add(Post(text="Reply", parent_id=post.id))

            root = rx.State(_reflex_internal_init=True)  # ty: ignore[unknown-argument]
            state = await root.get_state(IndexState)
            await IndexState.load_posts.fn(state)
            assert [value.text for value in state.posts.values()] == ["Post"]
            card_state = await root.get_state(PostCardState)
            await PostCardState.like_post.fn(card_state, post.id)
            assert state.posts[post.id].likes == 1
            await IndexState.load_posts.fn(state)
            assert state.posts[post.id].likes == 1

        asyncio.run(check())
