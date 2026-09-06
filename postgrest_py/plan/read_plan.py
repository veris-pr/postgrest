"""Read plan — port of ``src/PostgREST/Plan/ReadPlan.hs``.

A ``WrappedReadPlan`` is the AST node for a read. The slice carries the
top-level select/where/order/range plus a forest of embedded relations
(``embeds``), each resolved to a FK relationship (to-one → object, to-many →
array). The query builder recurses over ``embeds`` producing the
``LEFT JOIN LATERAL`` + ``row_to_json``/``json_agg`` SQL.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..media_type import MediaType
from ..range_query import NonnegRange
from ..schemacache.identifiers import QualifiedIdentifier
from ..schemacache import Table  # noqa: E402
from ..schemacache.identifiers import QualifiedIdentifier


@dataclass
class Embed:
    """A resolved embedded relation (port of the ``ReadPlan`` forest edge)."""

    name: str  # output JSON key (the relation name / alias)
    agg_alias: str  # ``relAggAlias`` — the LATERAL join alias (referenced in the parent SELECT + the join)
    from_alias: str  # ``fromAlias`` — the FROM alias inside the child subquery + the fk-condition child side
    to_one: bool  # True → object (M2O), False → array (O2M / M2M)
    join_cols: list[tuple[str, str]]  # (child_col, parent_col) FK condition
    inner: bool  # ``!inner`` → INNER JOIN (drop parent rows with no embed)
    child: "WrappedReadPlan"  # the embedded relation's own plan
    # M2M (many-to-many through a junction). When set, the child's FROM also
    # lists the junction table (implicit join) and the child WHERE carries the
    # junction→child + junction→parent conditions (port of ``fromF`` M2M branch +
    # ``getJoinConditions`` M2M).
    junction_qi: "QualifiedIdentifier | None" = None
    junction_child_cols: list[tuple[str, str]] = field(default_factory=list)  # (junction_col, child_col)
    junction_parent_cols: list[tuple[str, str]] = field(default_factory=list)  # (junction_col, parent_col)
    # Spread embed (``...rel(...)``): flatten the relation's columns into the
    # parent row instead of nesting under ``name``.
    spread: bool = False
    spread_fields: list[tuple[str, str | None]] = field(default_factory=list)  # (field, alias)
    # Legacy target-name matching (port of ``relIsLegacyTargetNameMatch``):
    # True when this embed was referenced by its relation name (not its alias)
    # in a filter/order/limit + ``url-use-legacy-target-names`` is on. Drives the
    # deprecation WARNING.
    rel_name: str = ""  # the relation name (``relName``)
    rel_alias: str | None = None  # the alias (``relAlias``), None if no alias
    legacy_match: bool = False

    @property
    def is_m2m(self) -> bool:
        return self.junction_qi is not None


@dataclass
class WrappedReadPlan:
    """Slice of Haskell ``data WrappedReadPlan`` / ``ReadPlan``."""

    qi: QualifiedIdentifier  # resolved, schema-qualified
    table: Table
    alias: str = "pgrst_root"  # FROM alias (referenced by embeds + filters)
    select: list[Any] = field(default_factory=list)  # list[SelectField] (top-level)
    where_: list[Any] = field(default_factory=list)  # list[LogicTree]
    order: list[Any] = field(default_factory=list)  # list[OrderTerm]
    range_: NonnegRange | None = None
    media: MediaType | None = None
    headers_only: bool = False
    embeds: list[Embed] = field(default_factory=list)
    # ``(relName, alias)`` pairs for embeds referenced by relation name while
    # ``url-use-legacy-target-names`` is on (port of ``legacyWarnings``) —
    # emitted as a deprecation WARNING by ``app.py``.
    legacy_warnings: list[tuple[str, str]] = field(default_factory=list)


__all__ = ["Embed", "WrappedReadPlan"]