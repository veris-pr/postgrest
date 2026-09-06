"""Mutate plan — port of ``src/PostgREST/Plan/MutatePlan.hs`` + the
``MutateReadPlan`` branch of ``CrudPlan``.

``MutatePlan`` is the AST for an INSERT/UPDATE/DELETE; ``MutateReadPlan`` pairs
it with the projection (the ``select`` items applied to the ``RETURNING`` set).
The full Haskell record carries ``CoercibleField`` (with transforms/defaults);
the slice carries plain ``Column`` (name + type) — enough for
``json_to_recordset`` typed columns and value casting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..media_type import MediaType
from ..schemacache import Column
from ..schemacache.identifiers import FieldName, QualifiedIdentifier


@dataclass
class Insert:
    """Port of ``MutatePlan.Insert``."""

    qi: QualifiedIdentifier
    cols: list[Column]  # columns being inserted (from payload keys), with types
    body: bytes | None  # raw JSON bytes (fed to json_to_recordset)
    on_conflict: tuple[str, list[FieldName]] | None  # (resolution, onc_cols)
    where_: list = field(default_factory=list)  # LogicTree (PUT pk match)
    returning: list[FieldName] = field(default_factory=list)
    pk_cols: list[FieldName] = field(default_factory=list)
    apply_defs: bool = False


@dataclass
class Update:
    """Port of ``MutatePlan.Update``."""

    qi: QualifiedIdentifier
    cols: list[Column]
    body: bytes | None
    where_: list = field(default_factory=list)
    returning: list[FieldName] = field(default_factory=list)
    apply_defs: bool = False


@dataclass
class Delete:
    """Port of ``MutatePlan.Delete``."""

    qi: QualifiedIdentifier
    where_: list = field(default_factory=list)
    returning: list[FieldName] = field(default_factory=list)


MutatePlan = Insert | Update | Delete


@dataclass
class MutateReadPlan:
    """Pairs a ``MutatePlan`` with the read projection over ``RETURNING``.

    Port of ``CrudPlan.MutateReadPlan`` (slice: ``select`` applied to returning
    is deferred — the slice returns all ``RETURNING`` columns).
    """

    mutate: MutatePlan
    qi: QualifiedIdentifier
    table: Any  # Table — for column types in the returning projection
    select: list = field(default_factory=list)  # list[SelectField] (Phase refinement)
    media: MediaType | None = None
    headers_only: bool = False


__all__ = ["Delete", "Insert", "MutatePlan", "MutateReadPlan", "Update"]