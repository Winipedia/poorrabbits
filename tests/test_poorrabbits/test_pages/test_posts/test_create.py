"""Test module."""

import asyncio

import pytest
import reflex as rx
from sqlalchemy import select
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

    @pytest.mark.parametrize("text", ["A post", ""])
    def test_create(
        self,
        text: str,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(create_module, "session", db_sessions.begin)

        async def check() -> None:
            state = CreatePostState(_reflex_internal_init=True)  # ty: ignore[unknown-argument]
            event = await CreatePostState.create.fn(state, {"text": text})
            assert isinstance(event, rx.event.EventSpec)
            assert {str(key): str(value) for key, value in event.args}["path"] == '"/"'

            async with db_sessions() as session:
                posts = list(await session.scalars(select(Post)))
                assert len(posts) == 1
                assert posts[0].text == text
                assert posts[0].parent_id is None

        asyncio.run(check())
