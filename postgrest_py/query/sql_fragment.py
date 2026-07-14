"""SQL fragments — port of ``src/PostgREST/Query/SqlFragment.hs``.

The security-critical core: every identifier from the request is escaped
(``escape_ident``) and every value is sent as a **parameter** (never
interpolated). Because asyncpg types params strictly (unlike PostgREST's
``unknown`` params that let PG infer), filter values are double-cast as
``$n::text::<coltype>`` — asyncpg infers ``text`` (accepts a Python str) and PG
coerces to the column type, faithfully reproducing PostgREST's behaviour.

Phase 2 subset: select projection, where logic forest, order, limit/offset,
and the operators. Phase 5 ports the rest (joins, resource-embedding JSON
aggregation, GUC headers/status, ``json_to_recordset`` payload parsing).
"""

from __future__ import annotations

from typing import Any

from ..apirequest.types import (
    AggregateFunction,
    Expr,
    Field,
    Filter,
    Fts,
    FtsOperator,
    In,
    Is,
    IsDistinctFrom,
    IsVal,
    JsonOp,
    LogicTree,
    NoOpExpr,
    Op,
    OpExpr,
    OpQuant,
    OrderRelationTerm,
    OrderTerm,
    Quantifier,
    SimpleOperator,
    Stmnt,
)
from ..plan.read_plan import WrappedReadPlan
from ..range_query import NonnegRange
from ..schemacache import Column, Table
from ..schemacache.identifiers import (
    FieldName,
    QualifiedIdentifier,
    escape_ident,
    from_qualified,
)

#: Outer row alias Haskell uses in its read statement (``json_agg(_postgrest_t)``).
ROW_ALIAS = "_postgrest_t"
SOURCE_CTE = "pgrst_source"

# --- operator → SQL maps (ports of ``simpleOperator``/``quantOperator``/``ftsOperator``) ---

_SIMPLE_OP_SQL = {
    SimpleOperator.NOT_EQUAL: "<>",
    SimpleOperator.CONTAINS: "@>",
    SimpleOperator.CONTAINED: "<@",
    SimpleOperator.OVERLAP: "&&",
    SimpleOperator.STRICTLY_LEFT: "<<",
    SimpleOperator.STRICTLY_RIGHT: ">>",
    SimpleOperator.NOT_EXTENDS_RIGHT: "&<",
    SimpleOperator.NOT_EXTENDS_LEFT: "&>",
    SimpleOperator.ADJACENT: "-|-",
}
_QUANT_OP_SQL = {
    "EQUAL": "=",
    "GREATER_THAN_EQUAL": ">=",
    "GREATER_THAN": ">",
    "LESS_THAN_EQUAL": "<=",
    "LESS_THAN": "<",
    "LIKE": "like",
    "ILIKE": "ilike",
    "MATCH": "~",
    "IMATCH": "~*",
}
_FTS_OP_SQL = {
    FtsOperator.FTS: "@@ to_tsquery",
    FtsOperator.FTS_PLAIN: "@@ plainto_tsquery",
    FtsOperator.FTS_PHRASE: "@@ phraseto_tsquery",
    FtsOperator.FTS_WEBSEARCH: "@@ websearch_to_tsquery",
}
_AGG_SQL = {
    AggregateFunction.SUM: "sum",
    AggregateFunction.AVG: "avg",
    AggregateFunction.COUNT: "count",
    AggregateFunction.MAX: "max",
    AggregateFunction.MIN: "min",
}
_IS_VAL_SQL = {
    IsVal.NULL: "NULL",
    IsVal.NOT_NULL: "NOT NULL",
    IsVal.TRUE: "TRUE",
    IsVal.FALSE: "FALSE",
    IsVal.UNKNOWN: "UNKNOWN",
}


# ---------------------------------------------------------------------------
# Identifier / column / JSON-path formatting (port of pgFmtIdent/Column/Field).
# ---------------------------------------------------------------------------


def pg_fmt_column(table_ref: str, name: str) -> str:
    """``pgFmtColumn`` — ``<table_ref>."col"`` (or ``<table_ref>.*`` for ``*``).

    ``table_ref`` is the already-rendered table reference — either
    ``from_qualified(qi)`` (``"schema"."table"``) for the flat path or an
    escaped alias (``"pgrst_root"``) for the embed path.
    """
    if name == "*":
        return f"{table_ref}.*"
    return f"{table_ref}.{escape_ident(name)}"


def pg_fmt_json_path(path: list[JsonOp], params: list) -> str:
    """``pgFmtJsonPath`` — parameterised ``->key``/``->>key``/``->idx``/``->>idx``."""
    out = ""
    for op in path:
        arrow = "->>" if op.arrow == "->>" else "->"
        if op.is_idx:
            n = _append_param(params, op.value)
            out += f"{arrow}${n}::int"
        else:
            n = _append_param(params, op.value)
            out += f"{arrow}${n}::text"
    return out


def _column_coltype(table: Table, name: str) -> str | None:
    col = table.column(name)
    return col.coltype if col else None


def _is_json_type(coltype: str) -> bool:
    return coltype in ("json", "jsonb")


def pg_fmt_field(table_ref: str, fld: Field, table_cols: Table, params: list) -> str:
    """``pgFmtField`` — column (+ optional JSON path), wrapping ``to_jsonb`` when
    the column isn't already json and a JSON path is applied."""
    base = pg_fmt_column(table_ref, fld.name)
    if not fld.json_path:
        return base
    coltype = _column_coltype(table_cols, fld.name)
    if coltype and not _is_json_type(coltype):
        base = f"to_jsonb({base})"
    return base + pg_fmt_json_path(fld.json_path, params)


# ---------------------------------------------------------------------------
# Value parameters — the double-cast trick (asyncpg infers text, PG coerces).
# ---------------------------------------------------------------------------


def _append_param(params: list, value: str) -> int:
    params.append(value)
    return len(params)


def _value_cast(coltype: str | None) -> str:
    """SQL cast suffix for a scalar value: ``::text::<coltype>`` (or ``::text``)."""
    if not coltype:
        return "::text"
    return f"::text::{coltype}"


def _array_cast(coltype: str | None) -> str:
    """SQL cast suffix for an ``in.`` array value: ``::text::<coltype[]>``.

    If the column is already an array (``coltype`` ends with ``[]``) the cast
    uses it directly; otherwise the element type is suffixed with ``[]``.
    """
    if not coltype:
        return "::text[]"
    if coltype.endswith("[]"):
        return f"::text::{coltype}"
    return f"::text::{coltype}[]"


def _pg_build_array_literal(vals: list[str]) -> str:
    """``pgBuildArrayLiteral`` — ``{a,b,c}`` with ``\\"``/``\\\\`` escaping."""
    def esc(x: str) -> str:
        x = x.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{x}"'
    return "{" + ",".join(esc(v) for v in vals) + "}"


# ---------------------------------------------------------------------------
# Filter / logic-tree formatting (port of ``pgFmtFilter`` / ``pgFmtLogicTree``).
# ---------------------------------------------------------------------------


def _value_coltype(fld: Field, table_cols: Table) -> str | None:
    """The type to cast a filter value to. JSON-path ``->>`` yields text, ``->``
    yields json; a plain field uses its column type."""
    if fld.json_path:
        last = fld.json_path[-1]
        return "text" if last.arrow == "->>" else "jsonb"
    return _column_coltype(table_cols, fld.name)


def pg_fmt_filter(table_ref: str, flt: Filter, table_cols: Table, params: list) -> str:
    """``pgFmtFilter`` — render one filter as SQL, appending value params."""
    op_expr = flt.op_expr
    if isinstance(op_expr, NoOpExpr):
        return ""  # unreachable: NoOpExpr filtered out by QueryParams
    assert isinstance(op_expr, OpExpr)
    lhs = pg_fmt_field(table_ref, flt.fld, table_cols, params)
    coltype = _value_coltype(flt.fld, table_cols)
    not_op = "NOT " if op_expr.has_not else ""
    op = op_expr.operation

    if isinstance(op, Op):
        n = _append_param(params, op.val)
        return f"{not_op}{lhs} {_SIMPLE_OP_SQL[op.simple_op]} ${n}{_value_cast(coltype)}"

    if isinstance(op, OpQuant):
        val = op.val
        # like/ilike: ``*`` in the value means ``%`` (Haskell ``T.map star val``).
        if op.quant_op.name in ("LIKE", "ILIKE"):
            val = val.replace("*", "%")
        n = _append_param(params, val)
        rhs = f"${n}::text" if op.quant_op.name in ("LIKE", "ILIKE") else f"${n}{_value_cast(coltype)}"
        if op.quant is Quantifier.ANY:
            rhs = f"ANY({rhs})"
        elif op.quant is Quantifier.ALL:
            rhs = f"ALL({rhs})"
        return f"{not_op}{lhs} {_QUANT_OP_SQL[op.quant_op.name]} {rhs}"

    if isinstance(op, In):
        if op.vals == [""]:
            return f"{not_op}{lhs} = ANY('{{}}') "
        n = _append_param(params, _pg_build_array_literal(op.vals))
        return f"{not_op}{lhs} = ANY(${n}{_array_cast(coltype)})"

    if isinstance(op, Is):
        return f"{not_op}{lhs} IS {_IS_VAL_SQL[op.is_val]}"

    if isinstance(op, IsDistinctFrom):
        n = _append_param(params, op.val)
        return f"{not_op}{lhs} IS DISTINCT FROM ${n}{_value_cast(coltype)}"

    if isinstance(op, Fts):
        parts = []
        if op.lang:
            parts.append(f"${_append_param(params, op.lang)}::text")
        parts.append(f"${_append_param(params, op.val)}::text")
        return f"{not_op}{lhs} {_FTS_OP_SQL[op.op]}({', '.join(parts)}) "

    raise AssertionError(f"unhandled operation: {op!r}")


def pg_fmt_logic_tree(table_ref: str, tree: LogicTree, table_cols: Table, params: list) -> str:
    """``pgFmtLogicTree`` — ``NOT (a AND b)`` for Expr, the filter for Stmnt."""
    if isinstance(tree, Stmnt):
        return pg_fmt_filter(table_ref, tree.flt, table_cols, params)
    if isinstance(tree, Expr):
        joiner = " AND " if tree.op.name == "AND" else " OR "
        inner = joiner.join(pg_fmt_logic_tree(table_ref, t, table_cols, params) for t in tree.forest)
        not_op = "NOT " if tree.has_not else ""
        return f"{not_op}({inner})"
    raise AssertionError(f"unhandled logic tree: {tree!r}")


# ---------------------------------------------------------------------------
# Order formatting (port of ``pgFmtOrderTerm``).
# ---------------------------------------------------------------------------


def pg_fmt_order_term(table_ref: str, term: Any, table_cols: Table, params: list) -> str:
    if isinstance(term, OrderTerm):
        base = pg_fmt_field(table_ref, term.fld, table_cols, params)
    elif isinstance(term, OrderRelationTerm):
        # Relation order references the embedded relation alias.
        base = pg_fmt_field(escape_ident(term.relation), term.fld, table_cols, params)
    else:
        raise AssertionError(f"unhandled order term: {term!r}")
    direction = f" {term.direction.value.upper()}" if term.direction else ""
    nulls = f" NULLS {term.null_order.name.split('_')[-1].capitalize()}" if term.null_order else ""
    # NULLS FIRST/LAST: Haskell renders ``NULLS FIRST``/``NULLS LAST``.
    if term.null_order is not None:
        nulls = " NULLS FIRST" if term.null_order.name == "FIRST" else " NULLS LAST"
    return f"{base}{direction}{nulls}"


# ---------------------------------------------------------------------------
# Select-item formatting (port of ``pgFmtSelectItem``).
# ---------------------------------------------------------------------------


def pg_fmt_select_item(table_ref: str, sel: Any, table_cols: Table, params: list) -> str:
    """``pgFmtSelectItem`` — render one selected field (alias/cast/aggregate)."""
    fld = sel.fld
    base = pg_fmt_field(table_ref, fld, table_cols, params)
    if sel.cast:
        base = f"{base}::{sel.cast}"
    if sel.agg_function is not None:
        agg = _AGG_SQL[sel.agg_function]
        # ``count(*)`` special form (fld name is "*").
        if sel.agg_function is AggregateFunction.COUNT and fld.name == "*":
            base = "count(*)"
        else:
            base = f"{agg}({base})"
        if sel.agg_cast:
            base = f"{base}::{sel.agg_cast}"
    if sel.alias:
        base = f'{base} AS {escape_ident(sel.alias)}'
    return base


# ---------------------------------------------------------------------------
# Limit/offset (port of ``limitOffsetF``).
# ---------------------------------------------------------------------------


def limit_offset_f(rng: NonnegRange | None, params: list) -> str:
    """``limitOffsetF`` — ``LIMIT $n OFFSET $m`` (params appended as ints).

    asyncpg infers ``bigint`` from ``LIMIT``/``OFFSET`` context, so the params
    must be Python ``int`` (a ``str`` would be rejected). Returns the clause
    with a leading space so it can follow ``WHERE``/``ORDER BY`` directly.
    """
    if rng is None or (rng.limit is None and rng.offset in (None, 0)):
        return ""
    parts = []
    if rng.limit is not None:
        n = _append_param(params, rng.limit)
        parts.append(f"LIMIT ${n}")
    if rng.offset is not None and rng.offset != 0:
        n = _append_param(params, rng.offset)
        parts.append(f"OFFSET ${n}")
    out = " ".join(parts)
    return f" {out}" if out else ""


__all__ = [
    "ROW_ALIAS",
    "SOURCE_CTE",
    "from_qualified",
    "limit_offset_f",
    "pg_fmt_column",
    "pg_fmt_field",
    "pg_fmt_filter",
    "pg_fmt_json_path",
    "pg_fmt_logic_tree",
    "pg_fmt_order_term",
    "pg_fmt_select_item",
]