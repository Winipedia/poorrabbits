"""Project entry point."""

import json
from pathlib import Path

import reflex as rx

from poorrabbits.pages.index import IndexState, index
from poorrabbits.pages.posts.create import create_post
from poorrabbits.pages.posts.view import ViewPostState, view_post

background_images = [
    f"/rabbits/{image.name}" for image in sorted(Path("assets/rabbits").iterdir())
]
head_components: list[rx.Component] = [
    rx.script(
        f"""
        (() => {{
            const photos = {json.dumps(background_images)};
            const photo = photos[Math.floor(Math.random() * photos.length)];
            document.documentElement.style.setProperty(
                "--background",
                `url("${{photo}}")`,
            );
        }})();
        """,
    ),
]

app = rx.App(
    stylesheets=["/background.css"],
    head_components=head_components,
)
app.add_page(index, on_load=IndexState.load_posts)
app.add_page(create_post)
app.add_page(view_post, route="/post/[post_id]", on_load=ViewPostState.load_post)
