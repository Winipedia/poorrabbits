"""Test module."""

import asyncio

import reflex as rx
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.components.post import PostCardState, compact_likes, post_card
from poorrabbits.models import post as post_module
from poorrabbits.models.post import Post


def test_compact_likes() -> None:
    """Test function."""
    assert ".format(1500)" in str(compact_likes(1500))


def test_post_card() -> None:
    """Test function."""
    post = Post(text="Post")
    post.id = 1
    card = post_card(post, PostCardState)
    assert isinstance(card, rx.Component)
    assert "/post/1" in str(card)
    assert "Like post" in str(card)
    assert "comments" in str(card)


class TestPostCardState:
    """Test class."""

    def test_like_post(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as db:
                post = Post(text="Post")
                db.add(post)

            state = PostCardState(
                posts={post.id: post},
                comment_counts={post.id: 0},
                _reflex_internal_init=True,  # ty: ignore[unknown-argument]
            )
            await PostCardState.like_post.fn(state, post.id)
            assert state.posts[post.id].likes == 1
            async with db_sessions() as db:
                assert (await db.get_one(Post, post.id)).likes == 1

        asyncio.run(check())
