"""Feed page and its state."""

import reflex as rx

from poorrabbits.components.post import PostCardState, post_card
from poorrabbits.core.database import session
from poorrabbits.core.routing import redirect_page
from poorrabbits.models.post import Post
from poorrabbits.pages.posts.create import create_post


def index() -> rx.Component:
    """Build the feed page with posts and a link to create one."""
    return rx.vstack(
        rx.heading("Posts"),
        rx.flex(
            rx.button("Create post", on_click=redirect_page(create_post)),
            justify="end",
            width="100%",
        ),
        rx.foreach(
            IndexState.posts.values(),
            lambda post: post_card(post, IndexState),
        ),
        align="center",
        spacing="4",
        width="100%",
        max_width="40em",
        margin="0 auto",
        padding="2em 1em",
    )


class IndexState(PostCardState):
    """Manage the posts loaded for the feed."""

    @rx.event
    async def load_posts(self) -> None:
        """Load posts that do not have a parent post."""
        async with session() as db:
            self.posts = {post.id: post for post in await db.scalars(Post.posts())}
