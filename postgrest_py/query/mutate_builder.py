"""Mutate query builder — port of ``Query/QueryBuilder.mutatePlanToQuery``.

Builds the INSERT/UPDATE/DELETE SQL from a ``MutatePlan``. Inserts/updates use
``json_to_recordset($body) AS _("col" <type>, ...)`` to turn the JSON payload
into typed rows (port of ``fromJsonBodyF``); deletes need no body. Values are
parameterised (the body is ``$1::json``); identifiers are escaped.

Phase 6 slice: no ``?columns=`` defaults, no ``Prefer: handling`` max-affected
enforcement in SQL (deferred), no PUT ``pgrst.inserted`` bookkeeping. The
``ON CONFLICT`` for upsert and ``Prefer: resolution`` are supported.
"""

from __future__ import annotations

from typing import Any

from ..plan.mutate_plan import Delete, Insert, Update
from ..schemacache import Table
from ..schemacache.identifiers import QualifiedIdentifier, escape_ident, from_qualified
from .sql_fragment import _append_param, pg_fmt_logic_tree


def _from_json_body(body: bytes | None, cols: list, include_select: bool,
                    is_object: bool, params: list) -> str:
    """Port of ``fromJsonBodyF`` (defaults off). Renders
    ``[SELECT pgrst_body.cols ] FROM (SELECT $n::json AS json_data) pgrst_payload,
    LATERAL (SELECT parsed_cols FROM json_to_record[set]($json) AS _(typed_cols)[LIMIT 1]) pgrst_body``
    """
    n = _append_param(params, body.decode("utf-8") if body else "null")
    json_fn = "json_to_record" if is_object else "json_to_recordset"
    limit_one = " LIMIT 1" if is_object else ""
    select_clause = (
        f"SELECT {', '.join('pgrst_body.' + escape_ident(c.name) for c in cols)} "
        if include_select
        else ""
    )
    parsed_cols = ", ".join(f"{escape_ident(c.name)} AS {escape_ident(c.name)}" for c in cols)
    typed_cols = ", ".join(f"{escape_ident(c.name)} {c.coltype}" for c in cols)
    return (
        f"{select_clause}"
        f"FROM (SELECT ${n}::json AS json_data) pgrst_payload, "
        f"LATERAL (SELECT {parsed_cols} FROM {json_fn}(pgrst_payload.json_data) "
        f"AS _({typed_cols}){limit_one}) pgrst_body "
    )


def _returning_f(qi: QualifiedIdentifier, returnings: list[str], extra: str = "") -> str:
    if not returnings and not extra:
        return "RETURNING 1"
    cols = ", ".join(f'{from_qualified(qi)}.{escape_ident(c)}' for c in returnings)
    body = cols if not extra else f"{cols}, {extra}"
    return f"RETURNING {body}"


def _on_conflict_f(on_conflict, cols: list) -> str:
    if on_conflict is None:
        return ""
    resolution, onc_cols = on_conflict
    if not onc_cols:
        return ""
    target = ", ".join(escape_ident(c) for c in onc_cols)
    if resolution == "ignore-duplicates":
        return f" ON CONFLICT({target}) DO NOTHING"
    # merge-duplicates: update each inserted col from EXCLUDED.
    set_clause = ", ".join(f"{escape_ident(c.name)} = EXCLUDED.{escape_ident(c.name)}" for c in cols)
    return f" ON CONFLICT({target}) DO UPDATE SET {set_clause}"


def mutate_plan_to_query(plan: Any, table: Table, params: list) -> str:
    """Port of ``QueryBuilder.mutatePlanToQuery`` (slice)."""
    qi = plan.qi

    if isinstance(plan, Insert):
        col_list = ", ".join(escape_ident(c.name) for c in plan.cols)
        cols_clause = f"({col_list}) " if plan.cols else ""
        body_clause = _from_json_body(
            plan.body, plan.cols, include_select=True,
            is_object=plan.body is not None and _is_json_object(plan.body), params=params,
        )
        onc = _on_conflict_f(plan.on_conflict, plan.cols)
        # For upsert (PUT pk match or on_conflict) we tag returned rows with
        # ``(xmax = 0)``: true for inserted rows, false for updated ones. This
        # replaces PostgREST's ``pgrst.inserted`` GUC bookkeeping and lets the
        # response pick 201 (inserted) vs 200/204 (updated).
        is_upsert = bool(plan.on_conflict or plan.where_)
        extra = "(xmax = 0) AS _pgrst_ins" if is_upsert else ""
        returning = _returning_f(qi, plan.returning, extra=extra)
        return (
            f"INSERT INTO {from_qualified(qi)} {cols_clause}"
            f"{body_clause}{onc} {returning}"
        )

    if isinstance(plan, Update):
        if not plan.cols:
            # No columns → invalid ``UPDATE SET {}``; select an empty result to
            # surface the right shape (port of the ``null uCols`` branch).
            empty = ", ".join(f'{from_qualified(qi)}.{escape_ident(c)}' for c in plan.returning)
            return f"SELECT {empty or 'NULL'} FROM {from_qualified(qi)} WHERE false"
        set_clause = ", ".join(
            f"{escape_ident(c.name)} = pgrst_body.{escape_ident(c.name)}" for c in plan.cols
        )
        body_clause = _from_json_body(
            plan.body, plan.cols, include_select=False,
            is_object=plan.body is not None and _is_json_object(plan.body), params=params,
        )
        where = ""
        if plan.where_:
            where = " WHERE " + " AND ".join(
                pg_fmt_logic_tree(from_qualified(qi), t, table, params) for t in plan.where_
            )
        returning = _returning_f(qi, plan.returning)
        return f"UPDATE {from_qualified(qi)} SET {set_clause} {body_clause}{where} {returning}"

    if isinstance(plan, Delete):
        where = ""
        if plan.where_:
            where = " WHERE " + " AND ".join(
                pg_fmt_logic_tree(from_qualified(qi), t, table, params) for t in plan.where_
            )
        returning = _returning_f(qi, plan.returning)
        return f"DELETE FROM {from_qualified(qi)}{where} {returning}"

    raise AssertionError(f"unhandled mutate plan: {plan!r}")


def _is_json_object(body: bytes) -> bool:
    """Light check (port of ``isJsonObject``): does the body look like an object?"""
    s = body.lstrip()
    return s.startswith(b"{")


__all__ = ["mutate_plan_to_query"]