"""Utilities for managing async database sessions."""

from functools import cache
lazy from contextlib import AbstractAsyncContextManager

import reflex as rx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


def session() -> AbstractAsyncContextManager[AsyncSession]:
    """Return a transactional async session context manager."""
    return session_factory().begin()


@cache
def session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the cached async session factory.

    Raises:
        ValueError: If no async database URL is configured.
    """
    config = rx.config.get_config()
    database_url = config.async_db_url
    if database_url is None:
        msg = "async database url must be configured."
        raise ValueError(msg)

    engine = create_async_engine(database_url, pool_pre_ping=True)
    return async_sessionmaker(engine, expire_on_commit=False)
