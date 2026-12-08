"""Project entry point."""

import reflex as rx


def index() -> rx.Component:
    """A simple page."""
    return rx.el.p("Are you a poor rabbit?")


app = rx.App()
app.add_page(index)
