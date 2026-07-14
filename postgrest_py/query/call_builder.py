"""Call query builder — port of ``Query/QueryBuilder.callPlanToQuery`` + the
body shaping in ``Statements.mainCall``.

Builds the RPC SQL from a ``CallReadPlan``. Args are named
(``"name" := $n::text::<paramtype>`` — the double-cast so asyncpg infers text
and PG coerces, mirroring PostgREST's ``unknown`` params; missing args →
``NULL::<type>``). The body is shaped by the return kind:
  - scalar single → ``json_agg(pgrst_scalar)->0`` (a bare value)
  - scalar setof  → ``json_agg(pgrst_scalar)`` (array of scalars)
  - composite setof → ``json_agg(_postgrest_t)`` (array of objects)
  - composite single → ``json_agg(_postgrest_t)->0`` (one object)
  - void → just ``SELECT func(args)`` (204, no body)
"""

from __future__ import annotations

from typing import Any

from ..plan.call_plan import CallReadPlan
from ..schemacache.identifiers import escape_ident, from_qualified
from .sql_fragment import ROW_ALIAS, SOURCE_CTE, _append_param, limit_offset_f


def _args_sql(plan: CallReadPlan, params: list) -> str:
    """``fmtArgs`` — named ``"p" := $n::text::type`` (NULL for missing args)."""
    parts: list[str] = []
    for p in plan.routine.params:
        val = plan.args.get(p.name)
        if val is not None:
            n = _append_param(params, val)
            parts.append(f"{escape_ident(p.name)} := ${n}::text::{p.param_type}")
        else:
            parts.append(f"{escape_ident(p.name)} := NULL::{p.param_type}")
    return ", ".join(parts)


def call_query(plan: CallReadPlan, params: list) -> tuple[str, bool]:
    """Build the RPC statement. Returns ``(sql, is_void)``."""
    routine = plan.routine
    qi = plan.qi
    call = f"{from_qualified(qi)}({_args_sql(plan, params)})"

    if routine.returns_void:
        # Execute the function (in a subquery so current_setting is read after it
        # runs) and surface its response.headers/status GUC overrides; main_tx
        # ignores page_total/body for void and returns 204 (unless overridden).
        return (
            f"SELECT nullif(current_setting('response.headers', true), '')::text AS response_headers, "
            f"nullif(current_setting('response.status', true), '')::text AS response_status "
            f"FROM (SELECT {call}) _pgrst_void",
            True,
        )

    if routine.returns_scalar:
        source = f"SELECT {call} AS pgrst_scalar"
        body_col = "_postgrest_t.pgrst_scalar"
    else:  # composite
        source = f"SELECT * FROM {call} pgrst_call"
        body_col = ROW_ALIAS

    # Limit/offset applies to setof results (paginating the function output).
    limit_offset = limit_offset_f(plan.range_, params) if routine.returns_setof else ""
    source_with_limit = f"{source}{limit_offset}"

    if routine.returns_setof:
        body_expr = f"coalesce(json_agg({body_col}), '[]'::json)"
    else:
        body_expr = f"coalesce(json_agg({body_col})->0, 'null')"

    sql = (
        f"WITH {SOURCE_CTE} AS ({source_with_limit}) "
        f"SELECT NULL::bigint AS total_result_set, "
        f"count(*)::bigint AS page_total, "
        f"{body_expr} AS body, "
        f"nullif(current_setting('response.headers', true), '')::text AS response_headers, "
        f"nullif(current_setting('response.status', true), '')::text AS response_status "
        f"FROM (SELECT * FROM {SOURCE_CTE}) {ROW_ALIAS}"
    )
    return sql, False


__all__ = ["call_query"]