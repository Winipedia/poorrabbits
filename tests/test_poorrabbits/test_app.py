"""Test module."""

import reflex as rx

from poorrabbits.app import index


def test_index() -> None:
    """Test function."""
    assert isinstance(index(), rx.Component)
