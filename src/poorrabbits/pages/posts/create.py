"""Page for creating a post."""

import reflex as rx
lazy from reflex.event import EventSpec

from poorrabbits.core.database import session
from poorrabbits.core.routing import page_url
from poorrabbits.models.post import Post
lazy from poorrabbits.pages.index import index


def create_post() -> rx.Component:
    """Build the post creation form."""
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
                    rx.link("Cancel", href=page_url(index)),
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
    """State for creating a post."""

    @rx.event
    async def create(self, form_data: dict[str, str]) -> EventSpec:
        """Save a post and return a redirect event for the feed.

        Args:
            form_data: Submitted form values, including `text`.

        Returns:
            A Reflex redirect event for the feed.
        """
        text = form_data["text"]

        async with session() as db, db.begin():
            db.add(Post(text=text))

        return rx.redirect(page_url(index))
