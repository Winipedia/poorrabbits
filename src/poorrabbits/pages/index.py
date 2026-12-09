"""Index page and its state."""

import reflex as rx
from reflex.vars import NumberVar, var_operation, var_operation_return
lazy from reflex.vars.base import CustomVarOperationReturn

from poorrabbits.core.database import session
from poorrabbits.core.routing import redirect_page
from poorrabbits.models.post import Post
from poorrabbits.pages.posts.create import create_post


def index() -> rx.Component:
    """Build the feed page with a vertical list of posts."""
    return rx.vstack(
        rx.heading("Posts"),
        rx.flex(
            rx.button("Create post", on_click=redirect_page(create_post)),
            justify="end",
            width="100%",
        ),
        rx.foreach(
            IndexState.posts.values(),
            lambda post: rx.card(
                rx.text(post.text, align="center", overflow_wrap="anywhere"),
                rx.el.button(
                    rx.icon(
                        "heart",
                        color="#ef4444",
                        fill="#ef4444",
                        position="absolute",
                        width="100%",
                        height="100%",
                    ),
                    rx.text(
                        compact_likes(post.likes),
                        position="relative",
                        color="black",
                        font_size="10px",
                        font_weight="bold",
                        line_height="1",
                        padding="0 12px",
                        white_space="nowrap",
                    ),
                    type="button",
                    on_click=IndexState.like_post(post.id),
                    aria_label=f"Like post, {post.likes} likes",
                    position="relative",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    background="transparent",
                    border="0",
                    padding="0",
                    cursor="pointer",
                    width="max-content",
                    min_width="36px",
                    aspect_ratio="1",
                    margin_left="auto",
                    margin_top="0.5em",
                    margin_right="-6px",
                    margin_bottom="-6px",
                ),
                width="100%",
            ),
        ),
        align="center",
        spacing="4",
        width="100%",
        max_width="40em",
        margin="0 auto",
        padding="2em 1em",
    )


@var_operation
def compact_likes(value: NumberVar[int]) -> CustomVarOperationReturn[str]:
    """Build a Reflex expression that formats a like count in compact notation."""
    return var_operation_return(
        js_expression=f"""
            new Intl.NumberFormat("en", {{
                notation: "compact",
                maximumFractionDigits: 1,
            }}).format({value!s})
        """,
        var_type=str,
    )


class IndexState(rx.State):
    """State for the index page."""

    posts: dict[int, Post]

    @rx.event
    async def like_post(self, post_id: int) -> None:
        """Add a like to a post."""
        await self.posts[post_id].like()

    @rx.event
    async def load_posts(self) -> None:
        """Load top-level posts."""
        async with session() as db:
            self.posts = {post.id: post for post in await db.scalars(Post.posts())}
