"""Version helpers — port of ``src/PostgREST/Version.hs``.

Haskell derives the version from the cabal ``VERSION_postgrest`` define. The
cabal ``version:`` field is ``15`` (single component) which, per ``Version.hs``,
is treated as a pre-release.
"""

from __future__ import annotations

# Mirrors cabal ``version: 15``. Single component → pre-release.
_VERSION_COMPONENTS: list[str] = ["15"]


def _is_pre_release() -> bool:
    """Versions with one component (e.g. ``15``) are pre-releases."""
    return len(_VERSION_COMPONENTS) == 1


def pretty_version() -> str:
    """User-friendly version, e.g. ``15.0`` or ``15 (pre-release)``.

    Port of ``prettyVersion`` in ``Version.hs``.
    """
    base = ".".join(_VERSION_COMPONENTS[:2])
    return f"{base} (pre-release)" if _is_pre_release() else base


def docs_version() -> str:
    """Version slug used in docs links, e.g. ``v1`` or ``latest``.

    Port of ``docsVersion`` in ``Version.hs``. Pre-releases link to ``latest``.
    """
    if _is_pre_release():
        return "latest"
    return f"v{'.'.join(_VERSION_COMPONENTS[:1])}"