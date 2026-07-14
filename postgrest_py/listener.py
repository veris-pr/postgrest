"""Listener — port of ``src/PostgREST/Listener.hs``.

A dedicated asyncpg connection runs ``LISTEN "<db-channel>"`` and reacts to
NOTIFY payloads:

  - empty / ``"reload schema"`` → reload the schema cache
    (``schemaCacheLoader``).
  - ``"reload config"`` → reload the in-DB config + role settings + secret
    (``readInDbConfig``), then clear the JWT cache if the secret changed.

The connection is retried with exponential backoff (cap 32s) if lost. The
listener is only started when ``db-channel-enabled`` is true.

``reload_config`` (SIGUSR2) + ``reload_schema_cache`` (SIGUSR1) are the same
operations triggered by signals (port of ``Unix.installSignalHandlers``).
"""

from __future__ import annotations

import asyncio

from . import app_state as _app_state
from . import logger as _logger
from .config import read_app_config
from .config.database import apply_in_db_config, query_db_settings, query_role_settings


async def reload_config(state: _app_state.AppState) -> None:
    """Port of ``AppState.readInDbConfig False`` — re-read the file + in-DB
    config + role settings, then clear the JWT cache if the secret changed.
    """
    conf = _app_state.get_config(state)
    old_secret = conf.jwt_secret
    try:
        new_conf = read_app_config(path=state.config_path)
    except Exception as exc:  # noqa: BLE001 — ConfigInvalidObs
        _logger.log_observation(f"Failed to reload config: {exc}")
        return
    if new_conf.db_config and state.pool is not None:
        try:
            db_settings = await query_db_settings(state.pool, new_conf.db_pre_config)
            new_conf = apply_in_db_config(new_conf, db_settings)
            new_conf.role_settings = await query_role_settings(state.pool)
        except Exception as exc:  # noqa: BLE001
            _logger.log_observation(f"Failed to reload in-DB config: {exc}")
    _app_state.put_config(state, new_conf)
    if new_conf.jwt_secret != old_secret:
        from .auth import clear_jwt_cache

        clear_jwt_cache()


async def reload_schema_cache(state: _app_state.AppState) -> None:
    """Port of ``AppState.schemaCacheLoader`` — re-query the schema cache."""
    from . import schemacache as _schemacache

    conf = _app_state.get_config(state)
    if state.pool is None:
        return
    try:
        scache = await _schemacache.query_schema_cache(conf, state.pool)
        _app_state.put_schema_cache(state, scache)
    except Exception as exc:  # noqa: BLE001
        _logger.log_observation(f"Failed to reload schema cache: {exc}")


def _handle_notification(state: _app_state.AppState, payload: str, queue: asyncio.Queue) -> None:
    """Port of ``handleNotification`` — enqueue the NOTIFY payload for serial
    processing (PostgREST handles notifications one at a time, so a 'reload
    schema' that follows 'reload config' sees the updated config)."""
    queue.put_nowait(payload)


async def _notification_consumer(state: _app_state.AppState, queue: asyncio.Queue) -> None:
    """Process NOTIFY payloads serially (port of ``forever waitForNotifications``)."""
    while True:
        payload = await queue.get()
        if payload in ("", "reload schema"):
            _logger.log_observation("Listener: got schema cache message on channel")
            await reload_schema_cache(state)
        elif payload == "reload config":
            _logger.log_observation("Listener: got config message on channel")
            await reload_config(state)
        # else: do nothing (port of the ``otherwise`` branch)


async def run_listener(state: _app_state.AppState) -> None:
    """Port of ``Listener.runListener`` + ``retryingListen``.

    Opens a dedicated connection, ``LISTEN``s on ``db-channel``, and dispatches
    notifications. Retries with exponential backoff (cap 32s) on connection
    loss. Runs forever (started as a background task in ``app.run``).
    """
    import asyncpg

    conf = _app_state.get_config(state)
    if not conf.db_channel_enabled:
        return
    delay = 1
    while True:
        conn = None
        try:
            conn = await asyncpg.connect(dsn=conf.db_uri)
            channel = conf.db_channel
            queue: asyncio.Queue = asyncio.Queue()
            asyncio.get_event_loop().create_task(_notification_consumer(state, queue))
            await conn.add_listener(
                channel,
                lambda _c, _pid, _ch, payload: _handle_notification(state, payload, queue),
            )
            _app_state.put_is_listener_on(state, True)
            if delay > 1:
                # We may have lost notifications while disconnected — refresh.
                await reload_schema_cache(state)
                delay = 1
            _logger.log_observation(f"Listener: listening on channel '{channel}'")
            # Hold the connection open; asyncpg dispatches NOTIFY callbacks on
            # its internal loop. Block until the connection is closed/lost.
            await asyncio.Event().wait()
        except Exception as exc:  # noqa: BLE001
            _app_state.put_is_listener_on(state, False)
            _logger.log_observation(
                f"Listener: connection lost ({exc}); retry in {delay}s"
            )
            if conn is not None:
                try:
                    await conn.close()
                except Exception:  # noqa: BLE001
                    pass
            await asyncio.sleep(delay)
            delay = min(delay * 2, 32)


__all__ = ["reload_config", "reload_schema_cache", "run_listener"]