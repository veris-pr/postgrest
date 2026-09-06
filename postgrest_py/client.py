"""Client — port of ``src/PostgREST/Client.hs``.

``ready`` implements the ``--ready`` CLI flag: it GETs the admin ``/ready``
endpoint and prints ``OK: http://<host>:<port>/ready`` (stdout, exit 0) on
success, or an ``ERROR: …`` message (stderr, exit 1) on failure. Mirrors the
Haskell error cases (no admin server, special hostname, not-ready, connection
refused, invalid URL).
"""

from __future__ import annotations

import sys

import httpx

from .config import AppConfig

_SPECIAL_HOSTS = {"*", "*4", "!4", "*6", "!6"}


def _wrap_ipv6(host: str) -> str:
    return f"[{host}]" if ":" in host else host


def ready(conf: AppConfig) -> None:
    """Port of ``Client.ready`` — probe the admin ``/ready`` endpoint."""
    admin_host = conf.admin_server_host or conf.server_host
    port = conf.admin_server_port

    if port is None:
        sys.stderr.write(
            "ERROR: Admin server is not running. Please check admin-server-port config.\n"
        )
        raise SystemExit(1)
    if admin_host in _SPECIAL_HOSTS:
        sys.stderr.write(
            f'ERROR: The `--ready` flag cannot be used when server-host is configured as "{admin_host}". '
            'Please update your server-host config to "localhost".\n'
        )
        raise SystemExit(1)

    url = f"http://{_wrap_ipv6(admin_host)}:{port}/ready"
    try:
        resp = httpx.get(url, timeout=5.0)
    except httpx.ConnectError as exc:
        sys.stderr.write(f"ERROR: connection refused to {url}\n")
        raise SystemExit(1) from exc
    except httpx.RequestError as exc:
        # Invalid URL / other request errors.
        sys.stderr.write(f"ERROR: invalid url - {url}\n")
        raise SystemExit(1) from exc

    if 200 <= resp.status_code < 300:
        sys.stdout.write(f"OK: {url}\n")
        raise SystemExit(0)
    sys.stderr.write(f"ERROR: {url}\n")
    raise SystemExit(1)


__all__ = ["ready"]