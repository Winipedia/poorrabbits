"""Post creation page and state."""

import reflex as rx
lazy from reflex.event import EventSpec

from poorrabbits.core.database import session
from poorrabbits.models.post import Post


def create_post() -> rx.Component:
    """Build a form for submitting a new post."""
    return rx.vstack(
        rx.heading("Create post"),
        rx.form(
            rx.vstack(
                rx.text("Post", as_="label", html_for="post-text"),
                rx.text_area(
                    id="post-text",
                    name="text",
                    placeholder="Write your post...",
                    width="100%",
                    min_height="10em",
                ),
                rx.hstack(
                    rx.button("Create post", type="submit"),
                    align="center",
                ),
                align="stretch",
                width="100%",
            ),
            on_submit=CreatePostState.create,
            width="100%",
        ),
        align="stretch",
        spacing="4",
        width="100%",
        max_width="40em",
        margin="0 auto",
        padding="2em 1em",
    )


class CreatePostState(rx.State):
    """Handle post creation submissions."""

    @rx.event
    async def create(self, form_data: dict[str, str]) -> EventSpec:
        """Create a post from the submitted form and redirect to it.

        Args:
            form_data: Submitted form values, including `text`.

        Returns:
            A Reflex redirect event for the post.
        """
        text = form_data["text"]

        post = Post(text=text)
        async with session() as db:
            db.add(post)

        return rx.redirect(f"/post/{post.id}")
