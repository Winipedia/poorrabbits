"""Test module."""

import reflex as rx

from poorrabbits.core.routing import page_url, redirect_page
from poorrabbits.pages.index import index
from poorrabbits.pages.posts.create import create_post


def test_page_url() -> None:
    """Test function."""
    assert page_url(index) == "/"
    assert page_url(create_post) == "/create-post"


def test_redirect_page() -> None:
    """Test function."""
    event = redirect_page(create_post)

    assert isinstance(event, rx.event.EventSpec)
    args = {str(key): str(value) for key, value in event.args}
    assert args["path"] == '"/create-post"'
