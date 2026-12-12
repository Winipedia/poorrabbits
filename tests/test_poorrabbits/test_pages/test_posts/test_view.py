"""Test module."""

import asyncio

import reflex as rx
from reflex.istate.data import PageData
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

import poorrabbits.app  # noqa: F401
from poorrabbits.components.post import PostCardState
from poorrabbits.models import post as post_module
from poorrabbits.models.post import Post
from poorrabbits.pages.posts import view as view_module
from poorrabbits.pages.posts.view import ViewPostState, view_post


def test_view_post() -> None:
    """Test function."""
    page = view_post()
    assert isinstance(page, rx.Component)
    assert f"{PostCardState.get_full_name()}.like_post" in str(page)
    assert 'aria-label":"Write a comment"' in str(page)
    assert 'as:"label"' not in str(page)


class TestViewPostState:
    """Test class."""

    def test_create_comment(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(view_module, "session", db_sessions.begin)
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as db:
                post = Post(text="Post")
                db.add(post)

            root = rx.State(_reflex_internal_init=True)  # ty: ignore[unknown-argument]
            state = await root.get_state(ViewPostState)
            root.rx_router_page = PageData(params={"post_id": str(post.id)})
            await ViewPostState.load_post.fn(state)
            assert state.comment_counts[post.id] == 0
            await ViewPostState.create_comment.fn(state, {"text": "Comment"})

            assert [comment.text for comment in state.comments] == ["Comment"]
            assert state.comment_counts[post.id] == 1
            assert state.comment_counts[state.comments[0].id] == 0
            assert state.posts[state.comments[0].id].text == "Comment"
            card_state = await root.get_state(PostCardState)
            await PostCardState.like_post.fn(card_state, state.comments[0].id)
            assert state.posts[state.comments[0].id].likes == 1
            assert state.posts[post.id].likes == 0
            async with db_sessions() as db:
                comment = await db.get_one(Post, state.comments[0].id)
                assert comment.text == "Comment"
                assert comment.parent_id == post.id
                assert comment.likes == 1

            await ViewPostState.create_comment.fn(state, {"text": "Another comment"})
            assert state.comment_counts[post.id] == 2  # noqa: PLR2004

        asyncio.run(check())

    def test_load_post(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(view_module, "session", db_sessions.begin)
        monkeypatch.setattr(post_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as db:
                post = Post(text="Post")
                db.add(post)
                await db.flush()
                db.add(Post(text="Comment", parent_id=post.id))

            root = rx.State(_reflex_internal_init=True)  # ty: ignore[unknown-argument]
            state = await root.get_state(ViewPostState)
            root.rx_router_page = PageData(params={"post_id": str(post.id)})
            await ViewPostState.load_post.fn(state)
            assert state.posts[state.post.id].text == "Post"
            assert [comment.text for comment in state.comments] == ["Comment"]
            assert state.comment_counts[post.id] == 1
            assert state.comment_counts[state.comments[0].id] == 0
            assert state.posts[state.comments[0].id].text == "Comment"
            assert len(state.posts) == 2  # noqa: PLR2004
            card_state = await root.get_state(PostCardState)
            await PostCardState.like_post.fn(card_state, post.id)
            assert state.posts[post.id].likes == 1
            assert state.posts[state.comments[0].id].likes == 0

        asyncio.run(check())
