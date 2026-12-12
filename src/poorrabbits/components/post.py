"""Components for displaying and interacting with posts."""

import reflex as rx
from reflex.vars import NumberVar, var_operation, var_operation_return
lazy from reflex.vars.base import CustomVarOperationReturn

from poorrabbits.models.post import Post


def post_card(post: Post, state: type[PostCardState]) -> rx.Component:
    """Build a post card with comment and like counts."""
    return rx.card(
        rx.link(
            rx.el.span(),
            href=f"/post/{post.id}",
            aria_label=f"Open post: {post.text}",
            position="absolute",
            inset="0",
        ),
        rx.text(
            post.text,
            align="center",
            overflow_wrap="anywhere",
            pointer_events="none",
        ),
        rx.hstack(
            rx.el.span(
                rx.icon(
                    "message-circle",
                    color="#6b7280",
                    position="absolute",
                    width="100%",
                    height="100%",
                ),
                rx.text(
                    state.comment_counts[post.id],
                    position="relative",
                    color="black",
                    font_size="10px",
                    font_weight="bold",
                    line_height="1",
                    padding="0 9px",
                    white_space="nowrap",
                ),
                role="img",
                aria_label=f"{state.comment_counts[post.id]} comments",
                position="relative",
                z_index="1",
                display="flex",
                align_items="center",
                justify_content="center",
                width="max-content",
                min_width="36px",
                aspect_ratio="1",
            ),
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
                on_click=state.like_post(post.id),
                aria_label=f"Like post, {post.likes} likes",
                position="relative",
                z_index="1",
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
            ),
            align_items="center",
            spacing="0",
            position="relative",
            width="max-content",
            margin_left="auto",
            margin_top="0.5em",
            margin_right="-6px",
            margin_bottom="-6px",
        ),
        position="relative",
        width="100%",
    )


@var_operation
def compact_likes(value: NumberVar[int] | int) -> CustomVarOperationReturn[str]:
    """Build a Reflex expression for a like count in compact notation."""
    return var_operation_return(
        js_expression=f"""
            new Intl.NumberFormat("en", {{
                notation: "compact",
                maximumFractionDigits: 1,
            }}).format({value!s})
        """,
        var_type=str,
    )


class PostCardState(rx.State):
    """Store posts, comment counts, and like actions."""

    posts: dict[int, Post]
    comment_counts: dict[int, int]

    @rx.event
    async def like_post(self, post_id: int) -> None:
        """Add one like to a post and update its local state."""
        await Post.like(post_id)
        self.posts[post_id].likes += 1
