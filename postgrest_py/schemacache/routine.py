"""Routine (function) introspection — port of ``src/PostgREST/SchemaCache/Routine.hs``.

A ``Routine`` is a cached PostgreSQL function: its parameters (name + type) and
return shape (scalar/composite, single/setof), plus variadic flag. This is the
Phase 6 subset needed for ``/rpc/<name>`` — volatility, isolation, media
handlers and the full ``baseFuncSqlQuery`` (SchemaCache.hs) arrive with Phase 3.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from ..schemacache.identifiers import QualifiedIdentifier, Schema


class RetKind(Enum):
    """Slice of ``data PgType``/``RetType``: how the function returns."""

    SCALAR = "scalar"  # base/enum/domain type
    COMPOSITE = "composite"  # row/table type
    VOID = "void"
    OTHER = "other"  # anyelement/pseudo — not handled in the slice


@dataclass
class RoutineParam:
    """Port of ``data RoutineParam`` (slice: name + type)."""

    name: str
    param_type: str  # ``ppTypeMaxLength`` — formatted type for casting
    required: bool = True
    variadic: bool = False


@dataclass
class Routine:
    """Port of ``data Routine = Function …`` (slice fields)."""

    qi: QualifiedIdentifier
    params: list[RoutineParam] = field(default_factory=list)
    returns_setof: bool = False  # ``SetOf`` vs ``Single``
    ret_kind: RetKind = RetKind.SCALAR
    ret_type: str = ""  # formatted return type
    has_variadic: bool = False
    # ``pdFuncSettings`` — the function's ``proconfig`` entries (SET clauses)
    # whose name matches ``db-hoisted-tx-settings``. Applied per-request via
    # ``set_config`` at the tx level (port of ``PreQuery.txVarQuery``
    # ``funcSettingsSql``) so they affect the whole transaction (e.g. the
    # count query + media-handler column transforms), not just the function.
    func_settings: list[tuple[str, str]] = field(default_factory=list)

    @property
    def returns_scalar(self) -> bool:
        return self.ret_kind is RetKind.SCALAR

    @property
    def returns_composite(self) -> bool:
        return self.ret_kind is RetKind.COMPOSITE

    @property
    def returns_void(self) -> bool:
        return self.ret_kind is RetKind.VOID


__all__ = ["RetKind", "Routine", "RoutineParam"]