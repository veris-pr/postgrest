"""Unit tests for ``range_query`` — locks v15 ``rangeStatusHeader`` semantics.

These encode the rules read from ``src/PostgREST/RangeQuery.hs`` so regressions
in the status/content-range logic are caught without needing the oracle.
"""

from __future__ import annotations

from postgrest_py.range_query import NonnegRange, range_status_header


def test_no_range_no_count_is_200_with_star_total() -> None:
    # ``GET /projects`` (5 rows, no ``Prefer: count``).
    status, cr = range_status_header(None, 5, None)
    assert (status, cr) == (200, "0-4/*")


def test_range_no_count_is_200_not_206() -> None:
    # v15: tableTotal Nothing => status 200 (not 206), even with a Range.
    status, cr = range_status_header(NonnegRange(0, 1), 2, None)
    assert (status, cr) == (200, "0-1/*")


def test_range_partial_with_count_is_206() -> None:
    status, cr = range_status_header(NonnegRange(0, 1), 2, 5)
    assert (status, cr) == (206, "0-1/5")


def test_range_full_with_count_is_200() -> None:
    status, cr = range_status_header(NonnegRange(0, 4), 5, 5)
    assert (status, cr) == (200, "0-4/5")


def test_empty_page_is_star_range() -> None:
    status, cr = range_status_header(None, 0, None)
    assert (status, cr) == (200, "*/*")


def test_out_of_range_with_count_is_416() -> None:
    # lower (10) > total (5) → 416; lower > upper → "*".
    status, cr = range_status_header(NonnegRange(10, 11), 0, 5)
    assert status == 416
    assert cr == "*/5"