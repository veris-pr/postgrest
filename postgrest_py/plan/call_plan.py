"""Call plan — port of ``src/PostgREST/Plan/CallPlan.hs`` + the ``CallReadPlan``
branch of ``CrudPlan``.

A ``CallReadPlan`` pairs a ``Routine`` with the call arguments (named, as
strings — cast to the param type in SQL) and the range. The slice resolves
args from query params (GET) or the JSON body (POST); the ``OnePosParam``/json
single-arg path and RPC result filters/order/embeds are deferred.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..media_type import MediaType
from ..range_query import NonnegRange
from ..schemacache.identifiers import QualifiedIdentifier
from ..schemacache.routine import Routine


@dataclass
class CallReadPlan:
    """Port of ``CrudPlan.CallReadPlan`` (slice)."""

    routine: Routine
    qi: QualifiedIdentifier
    args: dict[str, str] = field(default_factory=dict)  # named arg values
    range_: NonnegRange | None = None
    media: MediaType | None = None
    headers_only: bool = False
    is_get: bool = True


__all__ = ["CallReadPlan"]