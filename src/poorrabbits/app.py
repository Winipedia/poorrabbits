"""Project entry point."""

import reflex as rx

from poorrabbits.pages.index import IndexState, index
from poorrabbits.pages.posts.create import create_post

app = rx.App()
app.add_page(index, on_load=IndexState.load_posts)
app.add_page(create_post)
