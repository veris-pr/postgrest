"""DB layer — asyncpg facade, port of the ``hasql`` usage in PostgREST.

Haskell uses ``hasql``/``hasql-pool``/``hasql-transaction``; the Python
equivalent is ``asyncpg`` (native LISTEN/NOTIFY, prepared-statement cache).

Phase 0 skeleton: ``create_pool`` is defined but not yet wired into
``app.run`` (the catch-all route is a stub). The vertical slice will call it.
"""

from __future__ import annotations

import asyncpg

from .config import AppConfig


async def create_pool(conf: AppConfig) -> asyncpg.Pool:
    """Create the asyncpg connection pool — port of ``AppState.init`` pool setup.

    ``db_uri`` is a libpq-style DSN (``postgresql://...``); asyncpg accepts the
    same form and falls back to ``PG*`` env vars for unspecified components.
    """
    return await asyncpg.create_pool(
        dsn=conf.db_uri,
        min_size=0,
        max_size=conf.db_pool,
        command_timeout=conf.db_pool_acquisition_timeout,
    )


__all__ = ["create_pool"]