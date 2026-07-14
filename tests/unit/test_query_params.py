"""Unit tests for the query-param parser — mirror the Haskell doctests in
``src/PostgREST/ApiRequest/QueryParams.hs`` so the port is validated without
the oracle."""

from __future__ import annotations

import pytest

from postgrest_py.apirequest.query_params import (
    QPError,
    p_request_filter,
    p_request_order,
    p_request_select,
    parse,
)
from postgrest_py.apirequest.types import (
    AggregateFunction,
    Expr,
    Field,
    Filter,
    In,
    Is,
    IsVal,
    JoinType,
    JsonOp,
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
    SelectRelation,
    SimpleOperator,
    SpreadRelation,
    Stmnt,
)


# ---- parse / canonical -----------------------------------------------------

def test_canonical_is_sorted_with_empty_values() -> None:
    qp = parse(True, "a=1&c=3&b=2&d")
    assert qp.canonical == "a=1&b=2&c=3&d="


# ---- select ----------------------------------------------------------------

def test_select_fields() -> None:
    forest = p_request_select("name,location")
    assert forest == [
        (SelectField(fld=Field(name="name")), []),
        (SelectField(fld=Field(name="location")), []),
    ]


def test_select_star() -> None:
    assert p_request_select("*") == [(SelectField(fld=Field(name="*")), [])]


def test_select_alias_cast() -> None:
    forest = p_request_select("alias:name->jsonpath::cast")
    assert forest[0][0] == SelectField(
        fld=Field(name="name", json_path=[JsonOp(arrow="->", value="jsonpath")]),
        cast="cast",
        alias="alias",
    )


def test_select_relation() -> None:
    forest = p_request_select("client(id)")
    assert forest[0][0] == SelectRelation(
        relation="client", alias=None, hint=None, join_type=None
    )
    assert forest[0][1] == [(SelectField(fld=Field(name="id")), [])]


def test_select_nested_relation() -> None:
    forest = p_request_select("*,client(*,nested(*))")
    assert forest[0][0] == SelectField(fld=Field(name="*"))
    assert forest[1][0] == SelectRelation(
        relation="client", alias=None, hint=None, join_type=None
    )
    assert forest[1][1][1][0] == SelectRelation(
        relation="nested", alias=None, hint=None, join_type=None
    )


def test_select_spread() -> None:
    forest = p_request_select("*,...client(*),other(*)")
    assert forest[1][0] == SpreadRelation(relation="client", hint=None, join_type=None)
    assert forest[2][0] == SelectRelation(
        relation="other", alias=None, hint=None, join_type=None
    )


def test_select_count() -> None:
    forest = p_request_select("count()")
    assert forest[0][0] == SelectField(
        fld=Field(name="*"), agg_function=AggregateFunction.COUNT
    )


def test_select_embed_params() -> None:
    forest = p_request_select("alias:rel!hint!inner(*)")
    assert forest[0][0] == SelectRelation(
        relation="rel", alias="alias", hint="hint", join_type=JoinType.INNER
    )


# ---- filters ---------------------------------------------------------------

def test_filter_eq() -> None:
    path, flt = p_request_filter(False, "id", "eq.1")
    assert path == []
    assert flt == Filter(
        fld=Field(name="id"),
        op_expr=OpExpr(has_not=False, operation=OpQuant(
            quant_op=QuantOperator.EQUAL, quant=None, val="1"
        )),
    )


def test_filter_embedded_path() -> None:
    path, flt = p_request_filter(False, "a.b", "eq.0")
    assert path == ["a"]
    assert flt.fld == Field(name="b")


def test_filter_not_eq() -> None:
    _path, flt = p_request_filter(False, "id", "not.eq.5")
    assert flt.op_expr == OpExpr(
        has_not=True,
        operation=OpQuant(quant_op=QuantOperator.EQUAL, quant=None, val="5"),
    )


def test_filter_in() -> None:
    _path, flt = p_request_filter(False, "id", "in.(1,2,3)")
    assert flt.op_expr == OpExpr(has_not=False, operation=In(vals=["1", "2", "3"]))


def test_filter_is_null() -> None:
    _path, flt = p_request_filter(False, "client_id", "is.null")
    assert flt.op_expr == OpExpr(has_not=False, operation=Is(is_val=IsVal.NULL))


def test_filter_like() -> None:
    _path, flt = p_request_filter(False, "name", "like.Windows*")
    assert flt.op_expr.operation == OpQuant(
        quant_op=QuantOperator.LIKE, quant=None, val="Windows*"
    )


def test_filter_eq_any() -> None:
    _path, flt = p_request_filter(False, "id", "eq(any).5")
    assert flt.op_expr == OpExpr(
        has_not=False,
        operation=OpQuant(quant_op=QuantOperator.EQUAL, quant=Quantifier.ANY, val="5"),
    )


def test_filter_neq() -> None:
    _path, flt = p_request_filter(False, "id", "neq.3")
    assert flt.op_expr.operation == Op(simple_op=SimpleOperator.NOT_EQUAL, val="3")


def test_filter_rpc_noop() -> None:
    _path, flt = p_request_filter(True, "id", "val")
    assert isinstance(flt.op_expr, NoOpExpr)
    assert flt.op_expr.val == "val"


def test_filter_unknown_op_raises() -> None:
    with pytest.raises(QPError):
        p_request_filter(False, "a.b", "noop.0")


def test_filter_non_rpc_noop_raises() -> None:
    with pytest.raises(QPError):
        p_request_filter(False, "id", "val")


# ---- order -----------------------------------------------------------------

def test_order_desc_nullsfirst() -> None:
    _path, terms = p_request_order("order", "name.desc.nullsfirst")
    assert terms[0] == OrderTerm(
        fld=Field(name="name"),
        direction=OrderDirection.DESC,
        null_order=OrderNulls.FIRST,
    )


def test_order_json_asc_nullslast() -> None:
    _path, terms = p_request_order("order", "json_col->key.asc.nullslast")
    assert terms[0] == OrderTerm(
        fld=Field(name="json_col", json_path=[JsonOp(arrow="->", value="key")]),
        direction=OrderDirection.ASC,
        null_order=OrderNulls.LAST,
    )


def test_order_relation_term() -> None:
    _path, terms = p_request_order("order", "clients(json_col->key).desc.nullsfirst")
    assert terms[0] == OrderRelationTerm(
        relation="clients",
        fld=Field(name="json_col", json_path=[JsonOp(arrow="->", value="key")]),
        direction=OrderDirection.DESC,
        null_order=OrderNulls.FIRST,
    )


def test_order_mixed() -> None:
    _path, terms = p_request_order("order", "name,clients(name),id")
    assert terms[0] == OrderTerm(fld=Field(name="name"))
    assert terms[2] == OrderTerm(fld=Field(name="id"))


# ---- logic (and/or) --------------------------------------------------------

def test_logic_and() -> None:
    qp = parse(False, "and=(id.gt.1,id.lt.4)")
    assert len(qp.logic) == 1
    _path, tree = qp.logic[0]
    assert isinstance(tree, Expr)
    assert tree.forest[0] == Stmnt(
        flt=Filter(fld=Field(name="id"), op_expr=OpExpr(
            has_not=False,
            operation=OpQuant(quant_op=QuantOperator.GREATER_THAN, quant=None, val="1"),
        ))
    )


def test_logic_or_with_not() -> None:
    # Inside and()/or() the dot syntax is used (``field.op.val``), and negation
    # is ``field.not.op.val`` (the ``not`` belongs to the op, not the field).
    qp = parse(False, "or=(id.eq.1,client_id.not.is.null)")
    _path, tree = qp.logic[0]
    assert isinstance(tree, Expr)
    assert tree.forest[1].flt.op_expr.has_not is True


# ---- limit / offset --------------------------------------------------------

def test_limit_range() -> None:
    qp = parse(False, "limit=2")
    assert qp.ranges["limit"].lower == 0
    assert qp.ranges["limit"].upper == 1


def test_limit_offset_range() -> None:
    qp = parse(False, "limit=2&offset=1")
    assert qp.ranges["limit"].lower == 1
    assert qp.ranges["limit"].upper == 2