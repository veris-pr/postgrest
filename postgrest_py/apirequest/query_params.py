"""Query params parser — port of ``src/PostgREST/ApiRequest/QueryParams.hs``.

Parses the query string (``select``, filters, ``order``, ``limit``/``offset``,
``and``/``or``/``not``, ``columns``, ``on_conflict``) into a ``QueryParams``
record. Haskell uses Parsec combinators; this is a hand-written recursive-descent
port that mirrors each grammar production (``pFieldForest``, ``pTreePath``,
``pOpExpr``, ``pOrder``, ``pLogicTree``, ``pColumns``).

The grammar details that matter for fidelity:
  - field names: ``[a..z0..9_$ ]`` identifiers joined by ``-`` (but ``-`` not
    followed by ``>``), or a double-quoted value (escapes ``\\"`` / ``\\\\``).
  - JSON path: ``->key``/``->>key``/``->idx``/``->>idx`` (idx may be negative).
  - select: comma-separated ``alias:field->jp::cast.agg()::aggcast``, embeds
    ``rel(...)`` / ``...rel(...)`` (with ``!hint`` / ``!inner`` / ``!left``).
  - filters: ``[not.]op[.value]`` where op ∈ quant/simple/in/is/isdistinct/fts.
  - order: comma-separated ``field[.asc|.desc][.nullsfirst|.nullslast]`` or
    ``rel(field)[.dir][.nulls]``.

Phase 4 will generate SQL for embeds (``SelectRelation``/``SpreadRelation``);
the parser already produces them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from urllib.parse import parse_qsl

from .types import (
    AggregateFunction,
    Alias,
    Cast,
    EmbedPath,
    Expr,
    Field,
    Filter,
    Fts,
    FtsOperator,
    Hint,
    In,
    Is,
    IsDistinctFrom,
    IsVal,
    JoinType,
    JsonOp,
    JsonPath,
    LogicOperator,
    LogicTree,
    NoOpExpr,
    Op,
    OpExpr,
    OpQuant,
    OrderDirection,
    OrderNulls,
    OrderRelationTerm,
    OrderTerm,
    Quantifier,
    QuantOperator,
    SelectField,
    SelectItem,
    SelectRelation,
    SimpleOperator,
    SpreadRelation,
    Stmnt,
)
from ..range_query import NonnegRange


class QPError(Exception):
    """Port of ``data QPError = QPError Text Text`` — (message, hint)."""

    def __init__(self, message: str, hint: str = "") -> None:
        super().__init__(f"{message}: {hint}" if hint else message)
        self.message = message
        self.hint = hint


# ---------------------------------------------------------------------------
# QueryParams record — port of ``data QueryParams``.
# ---------------------------------------------------------------------------


@dataclass
class QueryParams:
    """Port of ``data QueryParams``."""

    canonical: str
    params: list[tuple[str, str]]  # qsParams — RPC args (no-op filters)
    ranges: dict[str, NonnegRange]  # qsRanges (limit/offset-derived)
    order: list[tuple[EmbedPath, list[Any]]]  # qsOrder
    logic: list[tuple[EmbedPath, LogicTree]]  # qsLogic (and/or)
    columns: set[str] | None  # qsColumns
    select: list[Any]  # qsSelect — forest of SelectItem (Node-like tuples)
    filters: list[tuple[EmbedPath, Filter]]  # qsFilters
    filters_root: list[Filter]  # qsFiltersRoot
    filters_not_root: list[tuple[EmbedPath, Filter]]  # qsFiltersNotRoot
    filter_fields: set[str]  # qsFilterFields
    on_conflict: list[str] | None  # qsOnConflict


# ---------------------------------------------------------------------------
# A tiny cursor-based parser — stands in for Parsec's parser state.
# Each ``parse_*`` takes a ``Cursor`` and returns a value, advancing the cursor.
# ---------------------------------------------------------------------------


class _Cursor:
    __slots__ = ("s", "i", "label")

    def __init__(self, s: str, label: str = "failed to parse") -> None:
        self.s = s
        self.i = 0
        self.label = label

    def at(self) -> str:
        return self.s[self.i] if self.i < len(self.s) else ""

    def peek(self, n: int = 1) -> str:
        return self.s[self.i : self.i + n]

    def advance(self, n: int = 1) -> str:
        chunk = self.s[self.i : self.i + n]
        self.i += n
        return chunk

    def eof(self) -> bool:
        return self.i >= len(self.s)

    def skip_ws(self) -> None:
        while self.at() in (" ", "\t"):
            self.i += 1

    def fail(self, msg: str) -> None:
        col = self.i + 1
        ch = self.at()
        unexp = "end of input" if ch == "" else '\"' + ch + '\"'
        # Port of ``showErrorMessages`` rendering: ``unexpected "<x>" expecting <msg>``
        raise QPError(f'"{self.label}" (line 1, column {col})', f'unexpected {unexp} expecting {msg}')


# Identifier char classes (mirror pIdentifierChar / pJsonKeyIdentifier).
_IDENT_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_ $")
_JSON_KEY_STOP = set("(-:.,>)")  # noneOf for pJsonKeyIdentifier


def _parse_quoted_value(c: _Cursor) -> str:
    """``pQuotedValue`` — ``"..."`` with ``\\\\`` and ``\\"`` escapes."""
    if c.at() != '"':
        c.fail("quoted value")
    c.advance()  # opening "
    out: list[str] = []
    while not c.eof():
        ch = c.at()
        if ch == "\\":
            c.advance()
            out.append(c.at())
            c.advance()
        elif ch == '"':
            c.advance()  # closing "
            return "".join(out)
        else:
            out.append(ch)
            c.advance()
    c.fail("closing quote")


def _parse_identifier(c: _Cursor) -> str:
    """``pIdentifier`` — many1 ident chars, stripped."""
    start = c.i
    while c.at() in _IDENT_CHARS:
        c.i += 1
    if c.i == start:
        c.fail("identifier")
    return c.s[start : c.i].strip()


def _parse_field_name(c: _Cursor) -> str:
    """``pFieldName`` — quoted value | identifiers joined by ``-`` (not ``->``)."""
    if c.at() == '"':
        return _parse_quoted_value(c)
    parts = [_parse_identifier(c)]
    # A lone '-' (not part of '->') separates dashed identifiers.
    while c.at() == "-" and c.peek(2)[1:2] != ">":
        c.advance()  # consume '-'
        parts.append(_parse_identifier(c))
    return "-".join(parts)


def _parse_json_path(c: _Cursor) -> JsonPath:
    """``pJsonPath`` — many (``->``|``->>``) (key|idx)."""
    ops: list[JsonOp] = []
    while c.peek(3) == "->>" or c.peek(2) == "->":
        arrow = c.advance(3 if c.peek(3) == "->>" else 2)  # '->' or '->>'
        # idx: optional '-' then digits, until a stopper; else key.
        if c.at().isdigit() or (c.at() == "-" and c.peek(2)[1:2].isdigit()):
            start = c.i
            if c.at() == "-":
                c.i += 1
            while c.at().isdigit():
                c.i += 1
            idx = c.s[start : c.i]
            # Haskell renders idx as "+n" / "-n"; keep the raw signed text.
            val = idx if idx.startswith("-") else "+" + idx
            ops.append(JsonOp(arrow=arrow, value=val, is_idx=True))
        else:
            # key: quoted | dashed json-key identifier
            if c.at() == '"':
                key = _parse_quoted_value(c)
            else:
                start = c.i
                while c.at() and c.at() not in _JSON_KEY_STOP:
                    c.i += 1
                if c.i == start:
                    c.fail("json key")
                key = c.s[start : c.i].strip()
            ops.append(JsonOp(arrow=arrow, value=key, is_idx=False))
    return ops


def _parse_field(c: _Cursor) -> Field:
    """``pField`` — ``pFieldName`` + optional ``pJsonPath`` (whitespace-trimmed)."""
    c.skip_ws()
    name = _parse_field_name(c)
    jp = _parse_json_path(c) if (c.peek(3) == "->>" or c.peek(2) == "->") else []
    c.skip_ws()
    return Field(name=name, json_path=jp)


# ---------------------------------------------------------------------------
# select — ``pFieldForest`` / ``pFieldTree`` / ``pFieldSelect`` / embeds.
# ---------------------------------------------------------------------------


def _alias(c: _Cursor) -> Alias | None:
    """Optional ``alias:`` — pFieldName followed by ':' (not '::')."""
    save = c.i
    c.skip_ws()
    try:
        name = _parse_field_name(c)
    except QPError:
        c.i = save
        return None
    if c.at() == ":" and c.peek(2) != "::":
        c.advance()  # ':'
        return name
    c.i = save
    return None


def _embed_params(c: _Cursor) -> tuple[Hint | None, JoinType | None]:
    """``pEmbedParams`` — up to two of ``!left``/``!inner``/``!hint``."""
    hint: Hint | None = None
    jt: JoinType | None = None
    for _ in range(2):
        if c.at() != "!":
            break
        c.advance()
        if c.peek(4) == "left":
            c.advance(4)
            jt = JoinType.LEFT
        elif c.peek(5) == "inner":
            c.advance(5)
            jt = JoinType.INNER
        else:
            hint = _parse_field_name(c)
    return hint, jt


def _parse_field_select(c: _Cursor) -> SelectField:
    """``pFieldSelect`` — ``[*] | count() | alias:field->jp::cast.agg()::aggcast``."""
    c.skip_ws()
    if c.at() == "*":
        c.advance()
        return SelectField(fld=Field(name="*"))
    alias = _alias(c)
    # count() special form: ``count()::cast`` (no field).
    if c.peek(6) == "count(":
        c.advance(6)
        if c.at() != ")":
            c.fail("')'")
        c.advance()  # ')'
        agg_cast = _opt_cast(c)
        return SelectField(fld=Field(name="*"), agg_function=AggregateFunction.COUNT, agg_cast=agg_cast, alias=alias)
    fld = _parse_field(c)
    cast = _opt_cast(c)
    agg = _opt_aggregate(c)
    agg_cast = _opt_cast(c)
    return SelectField(fld=fld, agg_function=agg, agg_cast=agg_cast, cast=cast, alias=alias)


def _opt_cast(c: _Cursor) -> Cast | None:
    if c.peek(2) == "::":
        c.advance(2)
        start = c.i
        while c.at() and (c.at().isalnum() or c.at() in "_ $"):
            c.i += 1
        if c.i == start:
            c.fail("cast name")
        return c.s[start : c.i].strip()
    return None


def _opt_aggregate(c: _Cursor) -> AggregateFunction | None:
    save = c.i
    if c.at() != ".":
        return None
    c.advance()  # '.'
    for fn, val in (
        (AggregateFunction.SUM, "sum"),
        (AggregateFunction.AVG, "avg"),
        (AggregateFunction.COUNT, "count"),
        (AggregateFunction.MAX, "max"),
        (AggregateFunction.MIN, "min"),
    ):
        if c.peek(len(val)) == val:
            c.advance(len(val))
            if c.peek(2) == "()":
                c.advance(2)
                return fn
            # not followed by () -> not an aggregate; backtrack
            c.i = save
            return None
    c.i = save
    return None


def _parse_select_tree(c: _Cursor) -> SelectItem:
    """``pFieldTree`` — spread | relation | field. Returns a SelectItem; the
    forest (children) is attached by the caller as a tuple ``(item, children)``."""
    c.skip_ws()
    if c.peek(3) == "...":
        c.advance(3)
        name = _parse_field_name(c)
        hint, jt = _embed_params(c)
        if c.at() != "(":
            c.fail("'('")
        c.advance()
        forest = _parse_field_forest(c)
        if c.at() != ")":
            c.fail("')'")
        c.advance()
        return SpreadRelation(relation=name, hint=hint, join_type=jt), forest
    # Try relation: ``alias:rel!params(...)`` — needs a '(' after the name.
    save = c.i
    try:
        alias = _alias(c)
        name = _parse_field_name(c)
        if name == "count":
            c.i = save
        else:
            hint, jt = _embed_params(c)
            if c.at() == "(":
                c.advance()
                forest = _parse_field_forest(c)
                if c.at() != ")":
                    c.fail("')'")
                c.advance()
                return SelectRelation(relation=name, alias=alias, hint=hint, join_type=jt), forest
            # not a relation — backtrack and parse as a field
            c.i = save
    except QPError:
        c.i = save
    sel = _parse_field_select(c)
    return sel, []  # field has no children


def _parse_field_forest(c: _Cursor) -> list:
    """``pFieldForest`` — comma-separated trees (returns list of (item, forest))."""
    out: list = []
    c.skip_ws()
    if c.eof() or c.at() == ")":
        return out
    out.append(_parse_select_tree(c))
    c.skip_ws()
    while c.at() == ",":
        c.advance()
        out.append(_parse_select_tree(c))
        c.skip_ws()
    return out


def p_request_select(sel_str: str) -> list:
    """``pRequestSelect`` — parse the ``select=`` value into a forest."""
    if sel_str == "" or sel_str == "*":
        # ``*`` selects all columns; represent as a single star field.
        if sel_str == "*":
            return [(SelectField(fld=Field(name="*")), [])]
        return []
    c = _Cursor(sel_str)
    forest = _parse_field_forest(c)
    c.skip_ws()
    if not c.eof():
        c.fail("end of select")
    return forest


# ---------------------------------------------------------------------------
# filters — ``pTreePath`` + ``pOpExpr``.
# ---------------------------------------------------------------------------


def _parse_tree_path(c: _Cursor) -> tuple[EmbedPath, Field]:
    """``pTreePath`` — ``pFieldName (sepBy1 '.')`` + optional json path;
    returns (init path, last field)."""
    parts = [_parse_field_name(c)]
    while c.at() == ".":
        c.advance()
        parts.append(_parse_field_name(c))
    jp = _parse_json_path(c) if (c.peek(3) == "->>" or c.peek(2) == "->") else []
    return parts[:-1], Field(name=parts[-1], json_path=jp)


_QUANT_OPS = {
    "eq": QuantOperator.EQUAL,
    "gte": QuantOperator.GREATER_THAN_EQUAL,
    "gt": QuantOperator.GREATER_THAN,
    "lte": QuantOperator.LESS_THAN_EQUAL,
    "lt": QuantOperator.LESS_THAN,
    "like": QuantOperator.LIKE,
    "ilike": QuantOperator.ILIKE,
    "match": QuantOperator.MATCH,
    "imatch": QuantOperator.IMATCH,
}
_SIMPLE_OPS = {
    "neq": SimpleOperator.NOT_EQUAL,
    "cs": SimpleOperator.CONTAINS,
    "cd": SimpleOperator.CONTAINED,
    "ov": SimpleOperator.OVERLAP,
    "sl": SimpleOperator.STRICTLY_LEFT,
    "sr": SimpleOperator.STRICTLY_RIGHT,
    "nxr": SimpleOperator.NOT_EXTENDS_RIGHT,
    "nxl": SimpleOperator.NOT_EXTENDS_LEFT,
    "adj": SimpleOperator.ADJACENT,
}
_FTS_OPS = {
    "fts": FtsOperator.FTS,
    "plfts": FtsOperator.FTS_PLAIN,
    "phfts": FtsOperator.FTS_PHRASE,
    "wfts": FtsOperator.FTS_WEBSEARCH,
}
_IS_VALS = {
    "null": IsVal.NULL,
    "not_null": IsVal.NOT_NULL,
    "true": IsVal.TRUE,
    "false": IsVal.FALSE,
    "unknown": IsVal.UNKNOWN,
}


def _parse_single_val(c: _Cursor) -> str:
    """``pSingleVal`` — the rest of the value (any chars). Used for top-level
    filters where the whole value belongs to one operation."""
    return c.s[c.i:]


def _parse_logic_single_val(c: _Cursor) -> str:
    """``pLogicSingleVal`` — value inside ``and(...)``/``or(...)``: a quoted value
    (followed by ``,``/``)``), a ``{pg-array}``, or bare chars until ``,``/``)``.
    """
    c.skip_ws()
    if c.at() == '"':
        return _parse_quoted_value(c)
    if c.at() == "{":
        start = c.i
        c.advance()
        while c.at() and c.at() != "}":
            c.i += 1
        if c.at() == "}":
            c.advance()
        return c.s[start : c.i]
    start = c.i
    while c.at() and c.at() not in ",)":
        c.i += 1
    return c.s[start : c.i]


def _parse_list_val(c: _Cursor) -> list[str]:
    """``pListVal`` — ``(elem, elem, ...)`` (quoted or bare)."""
    c.skip_ws()
    if c.at() != "(":
        c.fail("'('")
    c.advance()
    out: list[str] = []
    while True:
        c.skip_ws()
        if c.at() == '"':
            out.append(_parse_quoted_value(c))
        else:
            start = c.i
            while c.at() and c.at() not in ",)":
                c.i += 1
            out.append(c.s[start : c.i])
        c.skip_ws()
        if c.at() == ",":
            c.advance()
            continue
        if c.at() == ")":
            c.advance()
            return out
        c.fail("',' or ')'")


def _parse_op_expr(c: _Cursor, is_rpc_read: bool, original: str = "", single_val=_parse_single_val) -> Any:
    """``pOpExpr`` — ``[not.]operation``.

    For RPC reads, a value with no valid operator becomes ``NoOpExpr`` (an RPC
    argument) — port of ``pOpExpr <|> pure (NoOpExpr v)``. ``single_val`` is the
    value parser (``pSingleVal`` for top-level filters, ``pLogicSingleVal``
    inside ``and()``/``or()``).
    """
    try:
        has_not = False
        if c.peek(4) == "not.":
            c.advance(4)
            has_not = True
        op = _parse_operation(c, single_val)
        return OpExpr(has_not=has_not, operation=op)
    except QPError:
        if is_rpc_read:
            return NoOpExpr(val=original)
        raise


def _parse_operation(c: _Cursor, single_val=_parse_single_val) -> Any:
    # in. / is. / isdistinct. / fts[?]. / simple. / quant[?(any|all)].
    # Order matters: longer prefixes first (isdistinct before is; fts variants).
    if c.peek(10) == "isdistinct.":
        c.advance(10)
        return IsDistinctFrom(val=single_val(c))
    if c.peek(3) == "in.":
        c.advance(3)
        return In(vals=_parse_list_val(c))
    if c.peek(3) == "is.":
        c.advance(3)
        rest_lower = c.s[c.i :].lower()
        for k, v in _IS_VALS.items():
            if rest_lower[: len(k)] == k:
                c.advance(len(k))
                return Is(is_val=v)
        c.fail("isVal: (null, not_null, true, false, unknown)")
    # fts variants
    for op_name, op_val in _FTS_OPS.items():
        if c.peek(len(op_name)) == op_name:
            # fts may be followed by (lang) then .
            save = c.i
            c.advance(len(op_name))
            lang = None
            if c.at() == "(":
                c.advance()
                start = c.i
                while c.at() and c.at() != ")":
                    c.i += 1
                lang = c.s[start : c.i].strip() or None
                if c.at() != ")":
                    c.fail("')'")
                c.advance()
            if c.at() == ".":
                c.advance()
                return Fts(op=op_val, lang=lang, val=single_val(c))
            c.i = save  # not a complete fts op
    # simple ops (longest-first for prefix safety)
    for op_name in sorted(_SIMPLE_OPS, key=len, reverse=True):
        if c.peek(len(op_name)) == op_name and c.peek(len(op_name) + 1)[len(op_name):] == ".":
            c.advance(len(op_name) + 1)
            return Op(simple_op=_SIMPLE_OPS[op_name], val=single_val(c))
    # quant ops (with optional (any|all))
    for op_name in sorted(_QUANT_OPS, key=len, reverse=True):
        if c.peek(len(op_name)) == op_name:
            save = c.i
            c.advance(len(op_name))
            quant = None
            if c.at() == "(":
                c.advance()
                if c.peek(3) == "any":
                    c.advance(3)
                    quant = Quantifier.ANY
                elif c.peek(3) == "all":
                    c.advance(3)
                    quant = Quantifier.ALL
                if c.at() != ")":
                    c.i = save
                    continue
                c.advance()
            if c.at() == ".":
                c.advance()
                return OpQuant(quant_op=_QUANT_OPS[op_name], quant=quant, val=single_val(c))
            c.i = save
    c.fail('"not" or operator (eq, gt, ...)')


def p_request_filter(is_rpc_read: bool, key: str, value: str) -> tuple[EmbedPath, Filter]:
    """``pRequestFilter`` — ``(embed_path, Filter)``."""
    c = _Cursor(key)
    path, fld = _parse_tree_path(c)
    if not c.eof():
        c.fail("end of filter key")
    c2 = _Cursor(value, label=f'failed to parse filter ({value})')
    op_expr = _parse_op_expr(c2, is_rpc_read, original=value)
    return path, Filter(fld=fld, op_expr=op_expr)


# ---------------------------------------------------------------------------
# order — ``pOrder``.
# ---------------------------------------------------------------------------


def _parse_order_term(c: _Cursor) -> Any:
    c.skip_ws()
    # relation order: ``rel(field)[.dir][.nulls]``
    save = c.i
    name = _parse_field_name(c)
    if c.at() == "(":
        c.advance()
        fld = _parse_field(c)
        if c.at() != ")":
            c.fail("')'")
        c.advance()
        direction = _opt_dir(c)
        nulls = _opt_nulls(c)
        return OrderRelationTerm(relation=name, fld=fld, direction=direction, null_order=nulls)
    c.i = save
    fld = _parse_field(c)
    direction = _opt_dir(c)
    nulls = _opt_nulls(c)
    return OrderTerm(fld=fld, direction=direction, null_order=nulls)


def _opt_dir(c: _Cursor) -> OrderDirection | None:
    # ``.asc`` / ``.desc`` followed by ``.`` (nulls), ``,`` (next term) or end.
    if c.peek(4) == ".asc" and (c.i + 4 >= len(c.s) or c.s[c.i + 4] in (".", ",")):
        c.advance(4)
        return OrderDirection.ASC
    if c.peek(5) == ".desc" and (c.i + 5 >= len(c.s) or c.s[c.i + 5] in (".", ",")):
        c.advance(5)
        return OrderDirection.DESC
    return None


def _opt_nulls(c: _Cursor) -> OrderNulls | None:
    if c.peek(12) == ".nullsfirst" and (c.i + 12 >= len(c.s) or c.s[c.i + 12] == ","):
        c.advance(12)
        return OrderNulls.FIRST
    if c.peek(11) == ".nullslast" and (c.i + 11 >= len(c.s) or c.s[c.i + 11] == ","):
        c.advance(11)
        return OrderNulls.LAST
    return None


def p_request_order(key: str, value: str) -> tuple[EmbedPath, list]:
    c = _Cursor(key)
    path, _field = _parse_tree_path(c)
    c2 = _Cursor(value)
    terms = [_parse_order_term(c2)]
    while c2.at() == ",":
        c2.advance()
        terms.append(_parse_order_term(c2))
    return path, terms


# ---------------------------------------------------------------------------
# logic — ``pLogicTree`` (and/or/not).
# ---------------------------------------------------------------------------


def _parse_logic_tree(c: _Cursor) -> LogicTree:
    c.skip_ws()
    has_not = False
    if c.peek(4) == "not.":
        c.advance(4)
        has_not = True
    # Expr: ``and(...)`` / ``or(...)``; else Stmnt: ``field.op.value``
    if c.peek(4) == "and(" or c.peek(3) == "or(":
        op = LogicOperator.AND if c.peek(4) == "and(" else LogicOperator.OR
        c.advance(4 if op is LogicOperator.AND else 3)
        forest = _parse_logic_forest(c)
        if c.at() != ")":
            c.fail("')'")
        c.advance()
        return Expr(has_not=has_not, op=op, forest=forest)
    # Stmnt: field . opExpr (uses pLogicSingleVal — values stop at ','/')')
    fld = _parse_field(c)
    if c.at() != ".":
        c.fail("'.'")
    c.advance()
    op_expr = _parse_op_expr(c, is_rpc_read=False, original="", single_val=_parse_logic_single_val)
    return Stmnt(flt=Filter(fld=fld, op_expr=op_expr))


def _parse_logic_forest(c: _Cursor) -> list:
    out: list = []
    c.skip_ws()
    if c.at() == ")":
        return out
    out.append(_parse_logic_tree(c))
    c.skip_ws()
    while c.at() == ",":
        c.advance()
        out.append(_parse_logic_tree(c))
        c.skip_ws()
    return out


def p_request_logic_tree(key: str, value: str) -> tuple[EmbedPath, LogicTree]:
    # Port of ``pLogicPath`` + the ``op <> v`` concatenation in pRequestLogicTree.
    c = _Cursor(key)
    parts = [_parse_field_name(c)]
    while c.at() == ".":
        c.advance()
        parts.append(_parse_field_name(c))
    op = parts[-1]  # 'and' or 'or'
    has_not_in_path = "not" in parts
    embedpath = [p for p in parts[:-1] if p != "not"]
    op_str = ("not." + op) if has_not_in_path else op
    # The value is normally ``(...)``; prepend the resolved op so pLogicTree sees
    # ``and(...)`` / ``not.and(...)`` (Haskell does ``op <> v``).
    c2 = _Cursor(op_str + value)
    tree = _parse_logic_tree(c2)
    return embedpath, tree


# ---------------------------------------------------------------------------
# columns / on_conflict.
# ---------------------------------------------------------------------------


def _parse_columns(c: _Cursor) -> list[str]:
    out = [_parse_field_name(c)]
    c.skip_ws()
    while c.at() == ",":
        c.advance()
        out.append(_parse_field_name(c))
        c.skip_ws()
    return out


def p_request_columns(col_str: str | None) -> set[str] | None:
    if col_str is None:
        return None
    c = _Cursor(col_str)
    cols = _parse_columns(c)
    return set(cols)


# ---------------------------------------------------------------------------
# Top-level parse — port of ``QueryParams.parse``.
# ---------------------------------------------------------------------------


_RESERVED = {"select", "columns", "on_conflict"}
_RESERVED_EMBEDDABLE = {"order", "limit", "offset", "and", "or"}


def _last_word(key: str) -> str:
    return key.split(".")[-1]


def parse(is_rpc_read: bool, qs: str) -> QueryParams:
    """Port of ``QueryParams.parse``. ``qs`` is the raw query string."""
    qsl = parse_qsl(qs, keep_blank_values=True)  # [(k, v)] with '+' -> ' '
    qparams = [(k, v) for k, v in qsl]

    def lookup_param(needle: str) -> str | None:
        for k, v in qparams:
            if k == needle:
                return v
        return None

    nonempty = [(k, v) for k, v in qparams if v != ""]

    def ending_in(words: list[str], key: str) -> bool:
        return _last_word(key) in words

    select_val = lookup_param("select") or "*"
    on_conflict_val = lookup_param("on_conflict")
    columns_val = lookup_param("columns")
    order_kv = [(k, v) for k, v in nonempty if ending_in(["order"], k)]
    limits = [(k, v) for k, v in nonempty if ending_in(["limit"], k)]
    # offsets: rewrite last path segment to 'limit' so they merge in the ranges map.
    offsets = [
        (".".join(k.split(".")[:-1] + ["limit"]) if "." in k else "limit", v)
        for k, v in nonempty
        if ending_in(["offset"], k)
    ]
    logic_kv = [(k, v) for k, v in nonempty if ending_in(["and", "or"], k)]
    filters_kv = [
        (k, v)
        for k, v in nonempty
        if not ending_in(_RESERVED_EMBEDDABLE, k) and k not in _RESERVED
    ]

    # Parse each section.
    r_sel = p_request_select(select_val)
    r_order = [p_request_order(k, v) for k, v in order_kv]
    r_logic = [p_request_logic_tree(k, v) for k, v in logic_kv]
    r_cols = p_request_columns(columns_val)
    r_on_conflict = p_request_columns(on_conflict_val) if on_conflict_val is not None else None
    parsed_filters = [p_request_filter(is_rpc_read, k, v) for k, v in filters_kv]

    # Split filters with an op vs no-op (RPC params).
    r_flts: list[tuple[EmbedPath, Filter]] = []
    params: list[tuple[str, str]] = []
    for path, flt in parsed_filters:
        if isinstance(flt.op_expr, NoOpExpr):
            params.append((flt.fld.name, flt.op_expr.val))
        else:
            r_flts.append((path, flt))
    r_flts_root = [flt for path, flt in r_flts if not path]
    r_flts_not_root = [(path, flt) for path, flt in r_flts if path]
    r_flts_fields = {k for k, _ in filters_kv}

    # Ranges: merge limit + offset (offset key rewritten to 'limit').
    ranges = _build_ranges(limits, offsets)

    # Canonical query string (params sorted by key; empty values rendered as 'k=').
    canonical = "&".join(f"{k}={v}" for k, v in sorted(qparams, key=lambda kv: kv[0]))

    return QueryParams(
        canonical=canonical,
        params=params,
        ranges=ranges,
        order=r_order,
        logic=r_logic,
        columns=r_cols,
        select=r_sel,
        filters=r_flts,
        filters_root=r_flts_root,
        filters_not_root=r_flts_not_root,
        filter_fields=r_flts_fields,
        on_conflict=list(r_on_conflict) if r_on_conflict is not None else None,
    )


def _build_ranges(
    limits: list[tuple[str, str]], offsets: list[tuple[str, str]]
) -> dict[str, NonnegRange]:
    """``ranges`` — union of limit + offset params (offset merged under 'limit').

    Mirrors Haskell's ``limitParams``/``offsetParams``/``unionWith f``: for a
    given key, ``limit=N`` + ``offset=O`` → ``[O, O+N-1]``; ``limit`` alone →
    ``[0, N-1]``; ``offset`` alone → ``[O, ∞)``.
    """
    out: dict[str, NonnegRange] = {}
    for k, v in limits:
        try:
            n = int(v)
        except ValueError:
            continue
        out[k] = NonnegRange(lower=0, upper=n - 1) if n > 0 else NonnegRange(0, -1) if n == 0 else NonnegRange(0, None)
    for k, v in offsets:
        try:
            o = int(v)
        except ValueError:
            continue
        if k in out:
            # merge: existing limit [0, N-1] becomes [o, o+N-1]
            existing = out[k]
            n = (existing.upper - existing.lower + 1) if existing.upper is not None else None
            if n is not None:
                out[k] = NonnegRange(lower=o, upper=o + n - 1)
            else:
                out[k] = NonnegRange(lower=o, upper=None)
        else:
            out[k] = NonnegRange(lower=o, upper=None)
    return out


__all__ = ["QPError", "QueryParams", "parse"]