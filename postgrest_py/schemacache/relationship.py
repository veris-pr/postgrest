"""Relationship introspection — port of ``src/PostgREST/SchemaCache/Relationship.hs``.

A ``Relationship`` is a foreign-key link from ``rel_table`` (the table that owns
the FK) to ``rel_foreign_table``. Cardinality from the owner's side is M2O
(many-to-one) or O2O; the reverse direction (from the foreign table back to the
owner) is O2M (one-to-many). ``rel_columns`` is ``[(owner_col, foreign_col)]``.

M2M (many-to-many) is detected in ``SchemaCache.addM2MRels``: a junction table
holding two FKs (both whose columns are a subset of the junction's PK) links a
source ``rel_table`` to a target ``rel_foreign_table``. The ``Junction`` carries
the junction table + the two FK constraints + the (swapped) join columns:
``jun_cols_source`` = ``[(source_col, junction_col)]`` (junction→source FK,
swapped so it reads ``junction.<jc> = <source>.<sc>``),
``jun_fcols`` = ``[(target_col, junction_col)]`` (junction→target FK, swapped).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from ..schemacache.identifiers import FieldName, QualifiedIdentifier


class Cardinality(Enum):
    M2O = "M2O"  # owner → one foreign row (to-one)
    O2O = "O2O"  # one-to-one
    O2M = "O2M"  # reverse: foreign → many owner rows (to-many)
    M2M = "M2M"  # many-to-many through a junction table


@dataclass
class Junction:
    """Port of ``data Junction`` (M2M)."""

    table: QualifiedIdentifier  # junction table (``junTable``)
    cons_source: str  # constraint: junction → source (``junConstraint1``)
    cons_target: str  # constraint: junction → target (``junConstraint2``)
    # ``junColsSource`` = swap <$> (junction→source cols) = [(source_col, junction_col)]
    cols_source: list[tuple[FieldName, FieldName]] = field(default_factory=list)
    # ``junFcols`` = swap <$> (junction→target cols) = [(target_col, junction_col)]
    fcols: list[tuple[FieldName, FieldName]] = field(default_factory=list)


@dataclass
class Relationship:
    """Port of ``data Relationship`` (FK + M2M cases)."""

    rel_table: QualifiedIdentifier  # owner (has the FK); for M2M: the source table
    rel_foreign_table: QualifiedIdentifier  # referenced table; for M2M: the target
    rel_is_self: bool
    cardinality: Cardinality
    rel_columns: list[tuple[FieldName, FieldName]] = field(default_factory=list)
    constraint_name: str = ""
    junction: Junction | None = None  # M2M only

    @property
    def rel_is_to_one(self) -> bool:
        return self.cardinality in (Cardinality.M2O, Cardinality.O2O)


__all__ = ["Cardinality", "Junction", "Relationship"]