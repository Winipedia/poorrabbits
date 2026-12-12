"""Post model and query helpers."""

from typing import Self
lazy from collections.abc import Iterable

from sqlalchemy import ForeignKey, func, select, update
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy_abstractions.models import Model

from poorrabbits.core.database import session


class Post(Model):
    """A post or reply, optionally linked to a parent post."""

    text: Mapped[str] = mapped_column()
    likes: Mapped[int] = mapped_column(default=0)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("post.id"), default=None)

    @classmethod
    async def comment_counts(cls, posts: Iterable[Self]) -> dict[int, int]:
        """Load direct reply counts for all requested posts."""
        counts = {post.id: 0 for post in posts}
        async with session() as db:
            result = await db.execute(
                select(cls.parent_id, func.count(cls.id))
                .where(cls.parent_id.in_(counts.keys()))
                .group_by(cls.parent_id),
            )
        counts.update(result.all())
        return counts

    @classmethod
    async def like(cls, id_: int) -> None:
        """Increment a post's like count."""
        async with session() as db:
            await db.execute(
                update(cls).where(cls.id == id_).values(likes=cls.likes + 1),
            )

    @classmethod
    async def posts(cls) -> Iterable[Self]:
        """Load posts without a parent."""
        async with session() as db:
            return await db.scalars(select(cls).where(cls.parent_id.is_(None)))

    async def comments(self) -> Iterable[Post]:
        """Load direct replies to this post."""
        async with session() as db:
            return await db.scalars(select(Post).where(Post.parent_id == self.id))
