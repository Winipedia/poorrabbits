"""Test module."""

import asyncio

import reflex as rx
from sqlalchemy import select
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.models.post import Post
from poorrabbits.pages.posts import create as create_module
from poorrabbits.pages.posts.create import CreatePostState, create_post


def test_create_post() -> None:
    """Test function."""
    page = create_post()
    assert isinstance(page, rx.Component)


class TestCreatePostState:
    """Test class."""

    def test_create(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(create_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                session.add(Post(text="Previous post"))

            state = CreatePostState(_reflex_internal_init=True)  # ty: ignore[unknown-argument]
            event = await CreatePostState.create.fn(state, {"text": "A post"})
            assert isinstance(event, rx.event.EventSpec)

            async with db_sessions() as session:
                post = await session.scalar(select(Post).where(Post.text == "A post"))
                assert post is not None
                assert post.parent_id is None
                assert {str(key): str(value) for key, value in event.args}["path"] == (
                    f'"/post/{post.id}"'
                )

        asyncio.run(check())
