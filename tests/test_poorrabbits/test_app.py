"""Test module."""

from poorrabbits.app import app


def test_pages() -> None:
    """Test function."""
    assert set(app._unevaluated_pages) == {"index", "create-post"}  # noqa: SLF001
