"""Post detail page and state."""

import reflex as rx

from poorrabbits.components.post import PostCardState, post_card
from poorrabbits.core.database import session
from poorrabbits.models.post import Post


def view_post() -> rx.Component:
    """Build the post detail page with its comments and comment form."""
    return rx.vstack(
        rx.cond(
            ViewPostState.post,
            rx.vstack(
                rx.heading("Post"),
                post_card(
                    ViewPostState.posts[ViewPostState.post.id],
                    ViewPostState,
                ),
                rx.heading("Comments", size="5"),
                rx.foreach(
                    ViewPostState.comments,
                    lambda comment: post_card(
                        ViewPostState.posts[comment.id],
                        ViewPostState,
                    ),
                ),
                rx.form(
                    rx.vstack(
                        rx.text_area(
                            name="text",
                            aria_label="Write a comment",
                            placeholder="Write a comment...",
                            width="100%",
                        ),
                        rx.button("Comment", type="submit"),
                        align="stretch",
                        width="100%",
                    ),
                    on_submit=ViewPostState.create_comment,
                    reset_on_submit=True,
                    width="100%",
                ),
                align="stretch",
                width="100%",
            ),
            rx.text("Loading post..."),
        ),
        align="stretch",
        width="100%",
        max_width="40em",
        margin="0 auto",
        padding="2em 1em",
    )


class ViewPostState(PostCardState):
    """Manage the displayed post and its comments."""

    post: Post
    comments: list[Post]

    @rx.event
    async def create_comment(self, form_data: dict[str, str]) -> None:
        """Create a reply to the displayed post."""
        comment = Post(text=form_data["text"], parent_id=self.post.id)
        async with session() as db:
            db.add(comment)
        self.posts[comment.id] = comment
        self.comments.append(comment)
        self.comment_counts[comment.id] = 0
        self.comment_counts[self.post.id] += 1

    @rx.event
    async def load_post(self) -> None:
        """Load the selected post and its direct replies."""
        post_id = int(self.post_id)  # ty: ignore[missing-attribute]
        async with session() as db:
            self.post = await db.get_one(Post, post_id)

        self.comments = list(await self.post.comments())
        self.posts = {item.id: item for item in (self.post, *self.comments)}
        self.comment_counts = await Post.comment_counts(self.posts.values())
