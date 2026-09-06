"""Preferences — port of ``src/PostgREST/ApiRequest/Preferences.hs``.

Parses the ``Prefer:`` header into a ``Preferences`` record. PostgREST supports:
``count=exact|planned|estimated``, ``return=representation|minimal|headers-only``,
``resolution=merge-duplicates|ignore-duplicates``, ``handling=strict-lenient``,
``tx=commit|rollback``, ``max-affected=N``. Multiple directives are comma
separated. Phase 7 will emit the ``Prefer-Applied`` response header.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..config import AppConfig

#: Prefer directive name → our record field. Mirrors ``Prefer.fromHeaders``.
_PREFER_MAP = {
    "count": "count",
    "return": "representation",
    "resolution": "resolution",
    "handling": "handling",
    "tx": "transaction",
    "max-affected": "max_affected",
}


@dataclass
class Preferences:
    """Port of ``data Preferences``."""

    count: str | None = None
    representation: str | None = None
    resolution: str | None = None
    handling: str | None = None
    transaction: str | None = None
    max_affected: int | None = None


def user_preferences(conf: AppConfig, request) -> Preferences:  # noqa: ANN001
    """Port of ``ApiRequest.userPreferences`` (subset)."""
    pref = Preferences()
    header = request.headers.get("prefer") if hasattr(request, "headers") else None
    if not header:
        return pref
    for part in header.split(","):
        item = part.strip()
        if not item:
            continue
        if "=" in item:
            key, _, val = item.partition("=")
            key = key.strip().lower()
            val = val.strip()
        else:
            key, val = item.strip().lower(), ""
        field = _PREFER_MAP.get(key)
        if field is None:
            continue
        if field == "max_affected":
            try:
                pref.max_affected = int(val)
            except ValueError:
                pass
        else:
            setattr(pref, field, val)
    return pref


__all__ = ["Preferences", "user_preferences"]