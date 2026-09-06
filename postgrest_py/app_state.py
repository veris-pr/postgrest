"""App state — port of ``src/PostgREST/AppState.hs``.

Haskell keeps ``AppState`` as a record operated on by module-qualified free
functions (``AppState.init``, ``AppState.getConfig``, ``AppState.destroy``).
We mirror that: ``AppState`` is a dataclass record and the functions below take
``state`` as their first argument — no methods.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

from .config import AppConfig


@dataclass
class AppState:
    """Mutable runtime state — port of ``data AppState``.

    Only the fields needed for the Phase 0 skeleton are present; the rest
    (schema cache, pg version, JWT cache, debounced loader, SCacheStatus) are
    added in later phases.
    """

    conf: AppConfig
    # Path to the .conf file (None if env-only) — kept so the SIGUSR2/NOTIFY
    # config reload can re-read the file (port of ``configFilePath``).
    config_path: str | None = None
    app_killer: Callable[[], None] | None = None
    # ``statePool`` — asyncpg pool, created lazily in ``app.run``'s bootstrap.
    pool: object | None = None
    # ``stateSchemaCache`` — the loaded ``SchemaCache`` (``Maybe`` in Haskell).
    schema_cache: object | None = None
    # ``stateIsListenerOn`` — True once the LISTEN connection is established
    # (port of ``putIsListenerOn``); used by ``/ready`` when the channel is on.
    is_listener_on: bool = False
    # Metrics (port of ``Metrics.MetricsState``) — counters/gauges for the
    # admin ``/metrics`` endpoint (Prometheus text format).
    schema_cache_loads_success: int = 0
    schema_cache_loads_fail: int = 0
    schema_cache_query_time_seconds: float = 0.0
    pool_timeouts: int = 0
    # ``stateConf`` is ``conf`` above; kept under the Haskell field name alias.
    _started_at: float = field(default_factory=time.monotonic)


def init(conf: AppConfig, app_killer: Callable[[], None] | None = None,
         config_path: str | None = None) -> AppState:
    """Port of ``AppState.init :: AppConfig -> IO () -> IO AppState``."""
    return AppState(conf=conf, app_killer=app_killer, config_path=config_path)


def destroy(state: AppState) -> None:
    """Port of ``AppState.destroy`` — close the pool if one was opened."""
    pool = state.pool
    if pool is None:
        return
    # asyncpg pools are closed via ``await pool.close()``; the async caller
    # (App lifespan) owns that. Here we only drop the reference.
    state.pool = None


def get_config(state: AppState) -> AppConfig:
    """Port of ``AppState.getConfig``."""
    return state.conf


def put_config(state: AppState, conf: AppConfig) -> None:
    """Port of ``AppState.putConfig`` — swap the (reloaded) config."""
    state.conf = conf


def get_time(state: AppState) -> float:
    """Port of ``AppState.getTime`` — used for JWT expiry checks (Phase 8)."""
    return time.time()


def get_schema_cache(state: AppState):
    """Port of ``AppState.getSchemaCache`` — ``Maybe SchemaCache``."""
    return state.schema_cache


def put_schema_cache(state: AppState, scache) -> None:
    """Port of ``AppState.putSchemaCache`` — swap the (reloaded) cache."""
    state.schema_cache = scache


def put_is_listener_on(state: AppState, on: bool) -> None:
    """Port of ``AppState.putIsListenerOn`` — set the LISTEN-connection flag."""
    state.is_listener_on = on


def is_listener_on(state: AppState) -> bool:
    """Port of ``AppState`` ``stateIsListenerOn`` (used by ``/ready``)."""
    return state.is_listener_on


__all__ = [
    "AppState",
    "init",
    "destroy",
    "get_config",
    "put_config",
    "get_time",
    "get_schema_cache",
    "put_schema_cache",
    "put_is_listener_on",
    "is_listener_on",
]