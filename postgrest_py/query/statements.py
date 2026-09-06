"""Statements — port of ``src/PostgREST/Query/Statements.hs``.

``main_read``/``main_write`` assemble the read/mutate statements: a source CTE
(the recursive read / the mutate … RETURNING) wrapped by an outer
``SELECT total_result_set, page_total, body, response_headers, response_status``.
The GUC columns (``response.headers``/``response.status``) let a function
override the HTTP response (port of ``overrideStatusHeaders``).
"""

from __future__ import annotations

from ..plan.mutate_plan import MutateReadPlan, Insert
from ..plan.read_plan import WrappedReadPlan
from .mutate_builder import mutate_plan_to_query
from .read_builder import read_plan_to_query
from .sql_fragment import ROW_ALIAS, SOURCE_CTE, escape_ident, from_qualified

#: GUC response.headers/response.status columns (port of ``responseHeadersF``/
#: ``responseStatusF``). A function (RPC or pre-request) sets these via
#: ``set_config('response.headers', '[{"Name":"value"}]', true)`` /
#: ``set_config('response.status', '201', true)``; ``MainTx`` decodes them and
#: ``Response.overrideStatusHeaders`` applies them.
_GUC_COLS = (
    "nullif(current_setting('response.headers', true), '')::text AS response_headers, "
    "nullif(current_setting('response.status', true), '')::text AS response_status"
)


def main_read(plan: WrappedReadPlan, prefer_count: str | None = None,
              max_rows: int | None = None) -> tuple[str, list]:
    """Build the read statement — port of ``Statements.mainRead`` (slice)."""
    params: list = []
    inner, where_clause = read_plan_to_query(plan, params)
    root_ref = f"{from_qualified(plan.qi)} AS {escape_ident(plan.alias)}"

    rng = plan.range_
    has_limit = rng is not None and (rng.limit is not None or rng.offset not in (None, 0))
    should_count = prefer_count == "exact"
    if should_count and (max_rows is not None or has_limit):
        count_cte = f", pgrst_source_count AS (SELECT 1 FROM {root_ref}{where_clause})"
        total_select = "(SELECT count(*) FROM pgrst_source_count)::bigint"
    elif should_count:
        count_cte = ""
        total_select = "count(*)::bigint"
    else:
        count_cte = ""
        total_select = "NULL::bigint"

    # CSV output (port of ``asCsvF``): header from json_object_keys of the first
    # row + body = PG record-text sans outer parens (``substring(composite::text,
    # 2, len-2)``) joined by newlines. Nulls render as empty (PG record text).
    if plan.media is not None and not plan.media.is_json:
        sql = (
            f"WITH {SOURCE_CTE} AS ({inner}) "
            f"SELECT "
            f"(SELECT coalesce(string_agg(a.k, ','), '') FROM (SELECT json_object_keys(r)::text AS k FROM (SELECT row_to_json(hh) AS r FROM {SOURCE_CTE} AS hh LIMIT 1) s) a) "
            f"|| E'\\n' || "
            f"coalesce(string_agg(substring({ROW_ALIAS}::text, 2, length({ROW_ALIAS}::text) - 2), E'\\n'), '') AS body, "
            f"count(*)::bigint AS page_total, NULL::bigint AS total_result_set, {_GUC_COLS} "
            f"FROM (SELECT * FROM {SOURCE_CTE}) {ROW_ALIAS}"
        )
        return sql, params

    sql = (
        f"WITH {SOURCE_CTE} AS ({inner}){count_cte} "
        f"SELECT {total_select} AS total_result_set, "
        f"count(*)::bigint AS page_total, "
        f"coalesce(json_agg({ROW_ALIAS}), '[]'::json) AS body, "
        f"{_GUC_COLS} "
        f"FROM (SELECT * FROM {SOURCE_CTE}) {ROW_ALIAS}"
    )
    return sql, params


def main_write(plan: MutateReadPlan) -> tuple[str, list]:
    """Build the mutate statement — port of ``Statements.mainWrite`` (slice)."""
    params: list = []
    mutate_sql = mutate_plan_to_query(plan.mutate, plan.table, params)
    # Upsert (PUT pk match or on_conflict): tag rows with ``_pgrst_ins`` via
    # xmax so we can report 201 (inserted) vs 200/204 (updated), and drop the
    # helper column from the JSON body with a real-columns subquery.
    is_upsert = isinstance(plan.mutate, Insert) and (plan.mutate.on_conflict or plan.mutate.where_)
    if is_upsert:
        real_cols = ", ".join(escape_ident(c) for c in plan.mutate.returning)  # type: ignore[union-attr]
        sql = (
            f"WITH {SOURCE_CTE} AS ({mutate_sql}) "
            f"SELECT (SELECT count(*) FROM {SOURCE_CTE} s WHERE s._pgrst_ins)::bigint AS inserted, "
            f"count(*)::bigint AS page_total, "
            f"coalesce(json_agg({ROW_ALIAS}), '[]'::json) AS body, "
            f"{_GUC_COLS} "
            f"FROM (SELECT {real_cols} FROM {SOURCE_CTE}) {ROW_ALIAS}"
        )
    else:
        sql = (
            f"WITH {SOURCE_CTE} AS ({mutate_sql}) "
            f"SELECT count(*)::bigint AS page_total, "
            f"coalesce(json_agg({ROW_ALIAS}), '[]'::json) AS body, "
            f"{_GUC_COLS} "
            f"FROM (SELECT * FROM {SOURCE_CTE}) {ROW_ALIAS}"
        )
    return sql, params


__all__ = ["main_read", "main_write"]