"""Helpers for building Reflex page routes and redirects."""

lazy from types import FunctionType

import reflex as rx
from reflex.utils.format import to_kebab_case
lazy from reflex.event import EventSpec


def redirect_page(page: FunctionType) -> EventSpec:
    """Return a redirect event for a page function.

    Args:
        page: The page function whose name determines the destination.

    Returns:
        A Reflex redirect event.
    """
    return rx.redirect(page_url(page))


def page_url(page: FunctionType) -> str:
    """Derive a URL path from a page function's name.

    The name is converted to kebab-case; `index` maps to `/`.
    Explicitly configured routes are not considered.

    Args:
        page: The page function whose name determines the path.

    Returns:
        The derived URL path.
    """
    name = page.__name__
    if name == "index":
        name = ""
    return f"/{to_kebab_case(name)}"
