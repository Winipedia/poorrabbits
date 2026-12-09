"""Post model and queries."""

from typing import Self

from sqlalchemy import ForeignKey, Select, select, update
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy_abstractions.models import Model

from poorrabbits.core.database import session


class Post(Model):
    """A post or a reply to another post."""

    text: Mapped[str] = mapped_column()
    likes: Mapped[int] = mapped_column(default=0)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("post.id"), default=None)
    parent: Mapped[Post | None] = relationship(remote_side=lambda: Post.id, init=False)

    @classmethod
    def posts(cls) -> Select[Self]:
        """Return a query for top-level posts."""
        return select(cls).where(cls.parent_id.is_(None))

    def comments(self) -> Select[Post]:
        """Return a query for this post's direct replies."""
        return select(Post).where(Post.parent_id == self.id)

    async def like(self) -> None:
        """Add a like to this post."""
        async with session() as db:
            await db.execute(
                update(Post).where(Post.id == self.id).values(likes=Post.likes + 1),
            )
