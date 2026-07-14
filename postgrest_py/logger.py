"""Logger — port of ``src/PostgREST/Logger.hs`` + ``Logger/Apache.hs``.

Access logs go to stdout (Apache combined format); server diagnostics
(startup, errors, pool observations) go to stderr with a ``%d/%b/%Y:%T %z: ``
timestamp prefix. The io test harness merges stderr into stdout, so both appear
in the captured output; the first emitted line is the ``Starting PostgREST …``
startup observation.

This is the Phase 11 slice: startup logs + the Apache access log + the
log-level gate. The full observation bus (pool/listener/schema-cache-error
observations) grows over time.
"""

from __future__ import annotations

import sys
from datetime import datetime

from .config import AppConfig
from .version import pretty_version

#: Mirror of ``LogLevel`` ordering (crit < error < warn < info < debug).
_LOG_LEVELS = {"crit": 0, "error": 1, "warn": 2, "info": 3, "debug": 4}


def _level(conf: AppConfig) -> int:
    return _LOG_LEVELS.get((conf.log_level or "error").lower(), 1)


def _timestamp() -> str:
    """Port of ``formatZonedTime`` — ``%d/%b/%Y:%T %z``."""
    return datetime.now().astimezone().strftime("%d/%b/%Y:%T %z")


def log_observation(msg: str) -> None:
    """Port of ``logWithZTime`` — ``<time>: <msg>`` to stderr (line-buffered)."""
    sys.stderr.write(f"{_timestamp()}: {msg}\n")
    sys.stderr.flush()


def log_stdout(msg: str) -> None:
    """Emit a line to stdout (access log) — merged with stderr by the io harness."""
    sys.stdout.write(msg)
    sys.stdout.flush()


def should_log_response(conf: AppConfig, status: int) -> bool:
    """Port of ``shouldLogResponse`` — gate the access log by log-level + status."""
    lvl = _level(conf)
    if lvl >= 3:  # info/debug → always
        return True
    if status >= 500:
        return lvl >= 1  # error
    if status >= 400:
        return lvl >= 2  # warn
    return False


# ---------------------------------------------------------------------------
# Startup observations (port of ``observationMessages``).
# ---------------------------------------------------------------------------


def log_starting() -> None:
    log_observation(f"Starting PostgREST {pretty_version()}...")


def log_pool_init(pool_size: int) -> None:
    log_observation(f"Connection Pool initialized with a maximum size of {pool_size} connections")


def log_db_connected(pg_version: str) -> None:
    log_observation(f"Successfully connected to {pg_version}")


def log_schema_cache_queried(ms: float) -> None:
    log_observation(f"Schema cache queried in {ms:.1f} milliseconds")


def log_schema_cache_loaded(summary: str, ms: float) -> None:
    log_observation(f"Schema cache loaded {summary}")
    log_observation(f"Schema cache loaded in {ms:.1f} milliseconds")


def log_api_listening(address: str) -> None:
    log_observation(f"API server listening on {address}")


def log_admin_listening(address: str) -> None:
    log_observation(f"Admin server listening on {address}")


# ---------------------------------------------------------------------------
# Apache access log (port of ``apacheFormat``).
# ---------------------------------------------------------------------------


def log_access(conf: AppConfig, client: str, role: str | None, method: str,
               path: str, http_version: str, status: int, size: int | None,
               referer: str, user_agent: str) -> None:
    """Port of ``apacheFormat`` → stdout (gated by ``should_log_response``)."""
    if not should_log_response(conf, status):
        return
    user = role or "-"
    size_str = str(size) if size is not None else "-"
    line = (
        f'{client} - {user} [{_timestamp()}] '
        f'"{method} {path} {http_version}" {status} {size_str} '
        f'"{referer}" "{user_agent}"\n'
    )
    log_stdout(line)


__all__ = [
    "log_access", "log_admin_listening", "log_api_listening",
    "log_db_connected", "log_observation", "log_pool_init",
    "log_schema_cache_loaded", "log_schema_cache_queried", "log_starting",
    "should_log_response",
]