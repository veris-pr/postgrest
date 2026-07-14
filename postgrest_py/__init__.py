"""PostgREST — Python port of the Haskell PostgREST server.

Haskell source under ``src/PostgREST`` is the primary source of truth; this
package mirrors its module layout (see PORTING_PLAN.md §3.2).
"""

from __future__ import annotations

from .version import docs_version, pretty_version

__all__ = ["docs_version", "pretty_version", "__version__"]

# Packaging version (PEP 440). Mirrors the cabal ``version:`` field (15).
__version__ = "15.0.0a0"