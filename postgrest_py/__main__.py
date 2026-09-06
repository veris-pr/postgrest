"""Entry point for the ``postgrest`` console script — port of ``main/Main.hs``.

``Main.hs`` sets line buffering on stdout/stdin/stderr, then hands off to
``CLI.main``. We do the same here.
"""

from __future__ import annotations

import sys

from .cli import main

# Python stdio is already line-buffered when interactive and block-buffered
# otherwise; ``Main.hs`` forces line buffering. Reconfigure to match so logs
# flush promptly when piped (the io test harness reads our stdout).
for _stream in (sys.stdout, sys.stdin, sys.stderr):
    try:
        _stream.reconfigure(line_buffering=True)  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        pass


if __name__ == "__main__":
    main()