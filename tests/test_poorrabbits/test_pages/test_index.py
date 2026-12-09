"""Test module."""

import asyncio

import reflex as rx
from reflex.vars import LiteralVar
from sqlalchemy import event, update
lazy import pytest
lazy from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from poorrabbits.models import post as post_module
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
    page = index()
    assert isinstance(page, rx.Component)
    assert "Object.values" in str(page)
    assert "like_post" in str(page)
    assert "Like post" in str(page)


class TestIndexState:
    """Test class."""

    def test_like_post(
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
                other = Post(text="Other")
                session.add_all([post, other])

            state = IndexState(posts={}, _reflex_internal_init=True)  # ty: ignore[unknown-argument]
            await state.load_posts()
            state._clean()  # noqa: SLF001

            async with db_sessions.begin() as session:
                await session.execute(
                    update(Post).where(Post.id == post.id).values(likes=5),
                )

            statements: list[str] = []
            engine = db_sessions.kw["bind"].sync_engine

            def record_statement(
                _conn: object,
                _cursor: object,
                statement: str,
                *_args: object,
            ) -> None:
                statements.append(statement)

            event.listen(engine, "before_cursor_execute", record_statement)
            try:
                await IndexState.like_post.fn(state, post.id)
                await IndexState.like_post.fn(state, post.id)
                await IndexState.like_post.fn(state, other.id)
            finally:
                event.remove(engine, "before_cursor_execute", record_statement)

            assert {item.text: item.likes for item in state.posts.values()} == {
                "Post": 0,
                "Other": 0,
            }
            assert len(statements) == 3  # noqa: PLR2004
            assert all(statement.startswith("UPDATE ") for statement in statements)
            assert all(" RETURNING " not in statement for statement in statements)

            async with db_sessions() as session:
                saved = await session.get(Post, post.id)
                assert saved is not None
                assert saved.likes == 7  # noqa: PLR2004

            async with db_sessions.begin() as session:
                await session.delete(await session.get_one(Post, post.id))
            await state.load_posts()
            await IndexState.like_post.fn(state, other.id)
            assert {key: item.likes for key, item in state.posts.items()} == {
                other.id: 1,
            }
            await state.load_posts()
            assert state.posts[other.id].likes == 2  # noqa: PLR2004

        asyncio.run(check())

    def test_load_posts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        db_sessions: async_sessionmaker[AsyncSession],
    ) -> None:
        """Test method."""
        monkeypatch.setattr(index_module, "session", db_sessions.begin)

        async def check() -> None:
            async with db_sessions.begin() as session:
                post = Post(text="Post")
                session.add(post)
                await session.flush()
                session.add(Post(text="Reply", parent_id=post.id))

            state = IndexState(posts={}, _reflex_internal_init=True)  # ty: ignore[unknown-argument]
            await IndexState.load_posts.fn(state)
            assert {key: value.text for key, value in state.posts.items()} == {
                post.id: "Post",
            }

        asyncio.run(check())
