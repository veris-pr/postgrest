"""Shared pytest fixtures for the postgrest-py unit tests.

The black-box acceptance suite in ``test/io/`` is separate and runs the
``postgrest`` console script as a subprocess; these unit tests import the
package directly.
"""

from __future__ import annotations

import os
import sys

# Ensure the in-repo package is importable when tests run without an install.
HERE = os.path.dirname(__file__)
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)