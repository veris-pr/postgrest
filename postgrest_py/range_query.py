"""Range query parsing — port of ``src/PostgREST/RangeQuery.hs``.

PostgREST honours an HTTP ``Range: bytes=start-end`` header (and the bare
``start-end`` form) to limit/offset result rows, and emits a ``Content-Range``
header on responses. This module is the minimal slice: parse the header into a
``NonnegRange`` and compute the response status + ``Content-Range`` value.

The full Haskell module also handles ``restrictRange`` (clamping to
``db-max-rows``), ``convertToLimitZeroRange`` and the
``NegativeLimit``/``LowerGTUpper``/``OutOfBounds`` errors — those land in
Phase 2 (ApiRequest) where range validation against the schema cache happens.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NonnegRange:
    """A half-open ``[lower, upper]`` byte-style range, or unbounded sides.

    ``lower``/``upper`` are ``None`` when the header omits that bound, mirroring
    Haskell's ``Range`` (``Just n`` vs ``Nothing`` on each side).
    """

    lower: int | None
    upper: int | None

    @property
    def limit(self) -> int | None:
        """Rows to fetch: ``upper - lower + 1`` when both bounds are set."""
        if self.lower is None or self.upper is None:
            return None
        return self.upper - self.lower + 1

    @property
    def offset(self) -> int | None:
        return self.lower


def parse_range_header(header: str | None) -> NonnegRange | None:
    """Parse a ``Range:`` header into a ``NonnegRange``.

    Accepts both ``bytes=0-4`` (RFC) and the bare ``0-4`` form PostgREST allows
    (Haskell strips a leading ``"bytes="``). Returns ``None`` when no header is
    present (=> return all rows, subject to ``db-max-rows``).
    """
    if not header:
        return None
    text = header.strip()
    # Haskell: ``fromMaybe range $ T.stripPrefix "bytes=" range``.
    if text.lower().startswith("bytes="):
        text = text[len("bytes="):]
    if "-" not in text:
        return None
    low_s, _, high_s = text.partition("-")
    low = int(low_s) if low_s.strip() != "" else None
    high = int(high_s) if high_s.strip() != "" else None
    return NonnegRange(lower=low, upper=high)




def content_range_h(lower: int, upper: int, total: int | None) -> str:
    """Port of ``contentRangeH`` — ``rangeString/totalString`` where
    ``rangeString`` is ``lower-upper`` when ``total != 0 and lower <= upper``,
    else ``*``; ``totalString`` is ``*`` when total is None."""
    total_not_zero = total != 0
    from_in_range = lower <= upper
    range_str = f"{lower}-{upper}" if (total_not_zero and from_in_range) else "*"
    total_str = "*" if total is None else str(total)
    return f"{range_str}/{total_str}"

def range_status_header(
    rng: NonnegRange | None, query_total: int, table_total: int | None
) -> tuple[int, str]:
    """Compute ``(HTTP status, Content-Range value)`` — port of
    ``RangeQuery.rangeStatusHeader`` + ``contentRangeH``.

    Rules (faithful to v15 source):
      - ``lower`` defaults to 0 (no Range / unbounded lower); ``upper`` is
        ``lower + query_total - 1``.
      - ``rangeString`` is ``"lower-upper"`` when ``total != 0`` and
        ``lower <= upper``; otherwise ``"*"`` (e.g. an empty page).
      - ``totalString`` is ``"*"`` when no count was requested (``table_total``
        is ``None``), else the count.
      - Status: ``table_total`` is ``None``  -> **200** (no count known); else
        ``416`` if ``lower > total``, ``206`` if the page is partial, ``200``
        if it spans the whole set.
    """
    lower = 0 if rng is None or rng.lower is None else rng.lower
    upper = lower + query_total - 1

    total_str = "*" if table_total is None else str(table_total)
    # Haskell ``totalNotZero = Just 0 /= total`` (True when total is absent).
    total_not_zero = table_total != 0
    from_in_range = lower <= upper
    range_str = f"{lower}-{upper}" if (total_not_zero and from_in_range) else "*"

    if table_total is None:
        status = 200
    elif lower > table_total:
        status = 416
    elif (1 + upper - lower) < table_total:
        status = 206
    else:
        status = 200

    return status, f"{range_str}/{total_str}"


__all__ = ["NonnegRange", "all_range", "empty_range", "has_limit_zero", "parse_range_header", "range_intersection", "restrict_range", "content_range_h", "range_status_header"]


# ``allRange`` / ``emptyRange`` — ports of the Haskell constants. ``allRange``
# is ``[0, inf)`` (every non-negative row); ``empty_range`` is the empty range.
all_range = NonnegRange(lower=0, upper=None)
empty_range = NonnegRange(lower=0, upper=-1)


def has_limit_zero(rng: NonnegRange) -> bool:
    """Port of ``hasLimitZero`` — true when ``limit=0`` produced the ``[0,-1]`` range."""
    return rng.lower == 0 and rng.upper == -1


def range_intersection(a: NonnegRange, b: NonnegRange) -> NonnegRange:
    """Port of ``rangeIntersection`` — the overlap of two non-negative ranges.

    A ``None`` bound means unbounded on that side (``0`` below, ``+inf`` above).
    """
    la = a.lower if a.lower is not None else 0
    lb = b.lower if b.lower is not None else 0
    lower = max(la, lb)
    ua = a.upper  # None == +inf
    ub = b.upper
    if ua is None and ub is None:
        upper: int | None = None
    elif ua is None:
        upper = ub
    elif ub is None:
        upper = ua
    else:
        upper = min(ua, ub)
    return NonnegRange(lower=lower, upper=upper)


def restrict_range(limit: int | None, r: NonnegRange) -> NonnegRange:
    """Port of ``restrictRange`` — cap ``r`` to at most ``limit`` rows from its
    offset (used by ``db-max-rows`` to cap the response range)."""
    if limit is None:
        return r
    offset = r.lower if r.lower is not None else 0
    return range_intersection(r, NonnegRange(lower=offset, upper=offset + limit - 1))


# Insert these aliases above the functions that use them by moving the old
# ``__all__`` (kept here for diff readability) — the real export list is at the
# top of this block.