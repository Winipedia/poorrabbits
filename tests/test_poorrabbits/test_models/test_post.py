"""Test module."""

import asyncio

lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.models import post as post_module
from poorrabbits.models.post import Post


class TestPost:
    """Test class."""

    def test_comment_counts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test the direct reply counts for requested posts."""
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                other = Post(text="Other")
                empty = Post(text="Empty")
                session.add_all((post, other, empty))
                await session.flush()
                reply = Post(text="Reply", parent_id=post.id)
                session.add_all((reply, Post(text="Other reply", parent_id=other.id)))
                await session.flush()
                session.add(Post(text="Nested reply", parent_id=reply.id))

            counts = await Post.comment_counts(iter((post, reply, empty)))
            assert counts == {post.id: 1, reply.id: 1, empty.id: 0}
            assert await Post.comment_counts(()) == {}

        asyncio.run(check())

    def test_comments(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                other = Post(text="Other")
                session.add_all((post, other))
                await session.flush()
                reply = Post(text="Reply", parent_id=post.id)
                session.add_all((reply, Post(text="Other reply", parent_id=other.id)))
                await session.flush()
                session.add(Post(text="Nested reply", parent_id=reply.id))

            comments = await post.comments()
            assert tuple(comment.text for comment in comments) == ("Reply",)

        asyncio.run(check())

    def test_like(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                session.add(post)

            await Post.like(post.id)
            async with db_sessions() as session:
                saved = await session.get_one(Post, post.id)
                assert saved.likes == 1
                assert post.likes == 0

        asyncio.run(check())

    def test_posts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                session.add(post)
                await session.flush()
                session.add(Post(text="Reply", parent_id=post.id))

            posts = await Post.posts()
            assert tuple(post.text for post in posts) == ("Post",)

        asyncio.run(check())
