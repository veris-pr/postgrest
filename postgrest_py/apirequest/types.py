"""API request types — port of ``src/PostgREST/ApiRequest/Types.hs``.

The full Haskell module defines the ADTs that the query-string DSL parser
(``QueryParams.hs``) and the request builder (``ApiRequest.hs``) produce:
``SelectItem``, ``Filter``, ``OpExpr``, ``Operation``, the operator enums,
``LogicTree``, ``OrderTerm``, ``JsonPath``, ``Mutation``, ``Action``,
``InvokeMethod``. This ports the subset needed for reads + the action map;
mutations/RPC carry their types now so Phase 6 fills in the behaviour.

Conventions mirroring Haskell:
  - ``Field`` is ``(name, json_path)``.
  - ``EmbedPath`` is ``[Text]`` (a dotted path into an embedded relation).
  - Operator enums map 1:1 to the SQL in ``Query/SqlFragment.hs``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..range_query import NonnegRange
from ..schemacache.identifiers import QualifiedIdentifier

# ---------------------------------------------------------------------------
# JSON paths (``->`` / ``->>`` access) — port of ``JsonPath`` / ``JsonOperand``
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class JsonOp:
    """One step of a JSON path: ``->key`` / ``->>key`` / ``->idx`` / ``->>idx``.

    ``arrow`` is ``"->"`` (``JArrow``) or ``"->>"`` (``J2Arrow``); ``is_idx``
    distinguishes ``JKey`` (string key) from ``JIdx`` (integer index, rendered
    ``+n`` by Haskell).
    """

    arrow: str
    value: str
    is_idx: bool = False


JsonPath = list[JsonOp]


@dataclass(frozen=True)
class Field:
    """A field reference — port of ``type Field = (FieldName, JsonPath)``."""

    name: str
    json_path: JsonPath = field(default_factory=list)


EmbedPath = list[str]  # path into an embedded relation, e.g. ["clients", "name"]
Alias = str
Cast = str
Hint = str


# ---------------------------------------------------------------------------
# Select items — port of ``data SelectItem`` (SelectField/SelectRelation/Spread)
# ---------------------------------------------------------------------------


class AggregateFunction(Enum):
    """Port of ``data AggregateFunction``."""

    SUM = "sum"
    AVG = "avg"
    COUNT = "count"
    MAX = "max"
    MIN = "min"


class JoinType(Enum):
    """Port of ``data JoinType`` (embed join kind)."""

    INNER = "inner"
    LEFT = "left"


@dataclass(frozen=True)
class SelectField:
    """``SelectField`` — a plain field (with optional alias/cast/aggregate)."""

    fld: Field
    agg_function: AggregateFunction | None = None
    agg_cast: Cast | None = None
    cast: Cast | None = None
    alias: Alias | None = None


@dataclass(frozen=True)
class SelectRelation:
    """``SelectRelation`` — an embedded resource ``rel(...)`` (Phase 4 SQL)."""

    relation: str
    alias: Alias | None
    hint: Hint | None
    join_type: JoinType | None


@dataclass(frozen=True)
class SpreadRelation:
    """``SpreadRelation`` — a spread embed ``...rel(...)`` (Phase 4 SQL)."""

    relation: str
    hint: Hint | None
    join_type: JoinType | None


SelectItem = SelectField | SelectRelation | SpreadRelation


# ---------------------------------------------------------------------------
# Filters — port of ``data Filter`` / ``OpExpr`` / ``Operation`` + operators
# ---------------------------------------------------------------------------


class SimpleOperator(Enum):
    """Port of ``data SimpleOperator`` → SQL in ``simpleOperator``."""

    NOT_EQUAL = "neq"  # <>
    CONTAINS = "cs"  # @>
    CONTAINED = "cd"  # <@
    OVERLAP = "ov"  # &&
    STRICTLY_LEFT = "sl"  # <<
    STRICTLY_RIGHT = "sr"  # >>
    NOT_EXTENDS_RIGHT = "nxr"  # &<
    NOT_EXTENDS_LEFT = "nxl"  # &>
    ADJACENT = "adj"  # -|-


class QuantOperator(Enum):
    """Port of ``data QuantOperator`` (may take ``any``/``all`` quantifier)."""

    EQUAL = "eq"  # =
    GREATER_THAN_EQUAL = "gte"  # >=
    GREATER_THAN = "gt"  # >
    LESS_THAN_EQUAL = "lte"  # <=
    LESS_THAN = "lt"  # <
    LIKE = "like"  # like
    ILIKE = "ilike"  # ilike
    MATCH = "match"  # ~
    IMATCH = "imatch"  # ~*


class FtsOperator(Enum):
    """Port of ``data FtsOperator``."""

    FTS = "fts"  # @@ to_tsquery
    FTS_PLAIN = "plfts"  # @@ plainto_tsquery
    FTS_PHRASE = "phfts"  # @@ phraseto_tsquery
    FTS_WEBSEARCH = "wfts"  # @@ websearch_to_tsquery


class IsVal(Enum):
    """Port of ``data IsVal`` (whitelisted — rendered as SQL keywords, no param)."""

    NULL = "null"
    NOT_NULL = "not_null"
    TRUE = "true"
    FALSE = "false"
    UNKNOWN = "unknown"


class Quantifier(Enum):
    """Port of ``data OpQuantifier``."""

    ANY = "any"
    ALL = "all"


SingleVal = str
ListVal = list[str]


@dataclass(frozen=True)
class Op:
    simple_op: SimpleOperator
    val: SingleVal


@dataclass(frozen=True)
class OpQuant:
    quant_op: QuantOperator
    quant: Quantifier | None
    val: SingleVal


@dataclass(frozen=True)
class In:
    vals: ListVal


@dataclass(frozen=True)
class Is:
    is_val: IsVal


@dataclass(frozen=True)
class IsDistinctFrom:
    val: SingleVal


@dataclass(frozen=True)
class Fts:
    op: FtsOperator
    lang: str | None
    val: SingleVal


Operation = Op | OpQuant | In | Is | IsDistinctFrom | Fts


@dataclass(frozen=True)
class OpExpr:
    """``OpExpr hasNot operation`` — a single filter operation, optionally negated."""

    has_not: bool
    operation: Operation


@dataclass(frozen=True)
class NoOpExpr:
    """``NoOpExpr v`` — a value with no operator (RPC params only)."""

    val: SingleVal


OpExpr_ = OpExpr | NoOpExpr  # type: ignore[valid-type]


@dataclass(frozen=True)
class Filter:
    """Port of ``data Filter = Filter Field OpExpr``."""

    fld: Field
    op_expr: Any  # OpExpr | NoOpExpr


# ---------------------------------------------------------------------------
# Logic trees — port of ``data LogicTree`` (and/or/not boolean combinators)
# ---------------------------------------------------------------------------


class LogicOperator(Enum):
    AND = "and"
    OR = "or"


@dataclass(frozen=True)
class Stmnt:
    """``Stmnt flt`` — a leaf filter inside and()/or()."""

    flt: Filter


@dataclass(frozen=True)
class Expr:
    """``Expr hasNot op forest`` — ``not.and(...)`` / ``or(...)`` combinator."""

    has_not: bool
    op: LogicOperator
    forest: list["LogicTree"]


LogicTree = Stmnt | Expr


# ---------------------------------------------------------------------------
# Order — port of ``data OrderTerm`` / ``OrderRelationTerm``
# ---------------------------------------------------------------------------


class OrderDirection(Enum):
    ASC = "asc"
    DESC = "desc"


class OrderNulls(Enum):
    FIRST = "nullsfirst"
    LAST = "nullslast"


@dataclass(frozen=True)
class OrderTerm:
    fld: Field
    direction: OrderDirection | None = None
    null_order: OrderNulls | None = None


@dataclass(frozen=True)
class OrderRelationTerm:
    relation: str
    fld: Field
    direction: OrderDirection | None = None
    null_order: OrderNulls | None = None


OrderTerm_ = OrderTerm | OrderRelationTerm


# ---------------------------------------------------------------------------
# Mutations / RPC / actions — port of ``data Mutation`` / ``Action`` / ``DbAction``
# ---------------------------------------------------------------------------


class Mutation(Enum):
    CREATE = "insert"
    DELETE = "delete"
    SINGLE_UPSERT = "upsert"
    UPDATE = "update"


class InvokeMethod(Enum):
    """Port of ``data InvokeMethod``."""

    INV = "inv"  # POST /rpc/name
    INV_READ = "inv_read"  # GET/HEAD /rpc/name  (bool = isHead)


class ActionKind(Enum):
    """Slice of ``data Action`` / ``DbAction`` discriminants."""

    RELATION_READ = "relation_read"
    RELATION_MUTATE = "relation_mutate"
    ROUTINE = "routine"
    SCHEMA_READ = "schema_read"
    ROOT = "root"  # ``GET /`` → OpenAPI
    INFO = "info"  # OPTIONS


@dataclass
class Action:
    """Resolved action — port of ``Action``/``DbAction`` (flattened for simplicity).

    Only the fields relevant to the ``kind`` are populated.
    """

    kind: ActionKind
    qi: QualifiedIdentifier | None = None
    is_head: bool = False
    mutation: Mutation | None = None
    invoke_method: InvokeMethod | None = None
    schema: str | None = None


@dataclass
class ApiRequest:
    """Parsed request — port of ``data ApiRequest`` (slice fields).

    Phase 2 fills ``query_params``/``range_``/``ranges``/``columns``; later
    phases add ``payload``, ``headers``, ``cookies``, media-type negotiation.
    """

    action: Action
    method: str
    path: str
    qi: QualifiedIdentifier
    is_head: bool
    range_: NonnegRange | None  # ``iTopLevelRange``
    raw_query: str = ""  # the raw query string (for Content-Location canonical)
    query_params: Any = None  # QueryParams (set in Phase 2)
    preferences: Any = None
    columns: set[str] | None = None  # ``iColumns``
    payload: Any = None  # ``iPayload`` — ProcessedJSON for mutations
    schema: str = ""  # resolved schema (``iSchema``)
    negotiated_by_profile: bool = False
    accepted_media: Any = None  # ``iAcceptMediaType`` resolved (Phase 7 full negotiation)


__all__ = [
    "Action",
    "ActionKind",
    "AggregateFunction",
    "Alias",
    "ApiRequest",
    "Cast",
    "EmbedPath",
    "Expr",
    "Field",
    "Filter",
    "Fts",
    "FtsOperator",
    "Hint",
    "In",
    "InvokeMethod",
    "Is",
    "IsDistinctFrom",
    "IsVal",
    "JoinType",
    "JsonOp",
    "JsonPath",
    "ListVal",
    "LogicOperator",
    "LogicTree",
    "Mutation",
    "NoOpExpr",
    "Op",
    "OpExpr",
    "OpQuant",
    "Operation",
    "OrderDirection",
    "OrderNulls",
    "OrderRelationTerm",
    "OrderTerm",
    "Quantifier",
    "QuantOperator",
    "SelectField",
    "SelectItem",
    "SelectRelation",
    "SimpleOperator",
    "SingleVal",
    "SpreadRelation",
    "Stmnt",
]