"""Post model and query helpers."""

from typing import Self

from sqlalchemy import ForeignKey, Select, select, update
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy_abstractions.models import Model

from poorrabbits.core.database import session


class Post(Model):
    """A post or reply, optionally linked to a parent post."""

    text: Mapped[str] = mapped_column()
    likes: Mapped[int] = mapped_column(default=0)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("post.id"), default=None)

    @classmethod
    async def like(cls, id_: int) -> None:
        """Increment a post's like count."""
        async with session() as db:
            await db.execute(
                update(cls).where(cls.id == id_).values(likes=cls.likes + 1),
            )

    @classmethod
    def posts(cls) -> Select[Self]:
        """Return a query for posts without a parent."""
        return select(cls).where(cls.parent_id.is_(None))

    def comments(self) -> Select[Post]:
        """Return a query for direct replies to this post."""
        return select(Post).where(Post.parent_id == self.id)
