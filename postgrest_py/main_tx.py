"""MainTx — port of ``src/PostgREST/MainTx.hs``.

Executes the query in a transaction (read-only for GET), applies the role,
decodes the result row into a ``ResultSet`` (page count, body, inserted count,
GUC response headers/status), and rolls back on ``Prefer: tx=rollback``.

The GUC ``response.headers`` (a JSON array of ``{"Name":"value"}``) and
``response.status`` (an int string) are decoded here and applied by
``Response.overrideStatusHeaders`` (port of the same).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from . import app_state as _app_state
from .apirequest.types import ApiRequest
from .auth.types import AuthResult
from .config import AppConfig
from .query import MainQuery
from .schemacache.identifiers import escape_ident


@dataclass
class ResultSet:
    """Port of ``data ResultSet`` (``RSStandard``) — slice fields."""

    table_total: int | None
    query_total: int
    body: bytes
    inserted: int | None = None
    guc_headers: list[tuple[str, str]] = field(default_factory=list)
    guc_status: int | None = None


def _decode_guc_headers(raw: Any) -> list[tuple[str, str]]:
    """Port of ``decodeGucHeaders`` — ``[{"Name":"value"}, …]`` → [(name, value)]."""
    if not raw:
        return []
    try:
        arr = json.loads(raw) if isinstance(raw, str) else raw
    except (json.JSONDecodeError, TypeError):
        return []
    out: list[tuple[str, str]] = []
    if not isinstance(arr, list):
        return out
    for obj in arr:
        if isinstance(obj, dict):
            for k, v in obj.items():
                out.append((k, str(v)))
    return out


def _decode_guc_status(raw: Any) -> int | None:
    """Port of ``decodeGucStatus`` — ``"201"`` → 201."""
    if raw is None or raw == "":
        return None
    try:
        return int(raw)
    except (ValueError, TypeError):
        return None


async def main_tx(
    main_q: MainQuery,
    conf: AppConfig,
    auth: AuthResult,
    api_req: ApiRequest,
    plan,
    scache,
    state: _app_state.AppState,
) -> ResultSet:
    """Port of ``MainTx.mainTx`` (slice). Execute the read/mutate/call query."""
    pool = state.pool
    if pool is None:
        raise RuntimeError("DB pool not initialised")

    prefs = api_req.preferences
    should_rollback = bool(prefs and getattr(prefs, "transaction", None) == "rollback")

    async with pool.acquire() as conn:
        tx = conn.transaction(readonly=main_q.read_only)
        await tx.start()
        try:
            if auth.role:
                await conn.execute(f"SET LOCAL ROLE {escape_ident(auth.role)}")
                # Per-role DB settings (port of ``PreQuery.txVarQuery``
                # ``roleSettingsSql``): apply the impersonated role's
                # ``pg_db_role_setting`` GUCs via ``set_config`` (parameterized).
                for sname, sval in conf.role_settings.get(auth.role, {}).items():
                    await conn.execute("SELECT set_config($1, $2, true)", sname, sval)
            # Transaction variables (port of ``PreQuery.txVarQuery``): set the
            # request.* GUCs + search_path so RLS policies / functions can read
            # them. ``request.jwt.claims`` carries the JWT claims (+ role).
            import json as _json
            claims_json = _json.dumps({**auth.claims, "role": auth.role})
            await conn.execute("SELECT set_config($1, $2, true)",
                               "request.jwt.claims", claims_json)
            await conn.execute("SELECT set_config($1, $2, true)",
                               "request.method", api_req.method)
            await conn.execute("SELECT set_config($1, $2, true)",
                               "request.path", api_req.path)
            schemas = ", ".join(escape_ident(s) for s in [api_req.schema, *conf.db_extra_search_path] if s)
            await conn.execute(f"SELECT set_config('search_path', '{schemas}', true)")
            # Hoisted function settings (port of ``PreQuery.txVarQuery``
            # ``funcSettingsSql``): for an RPC, apply the routine's hoisted
            # ``proconfig`` SET clauses at the tx level so they affect the whole
            # transaction (count query + media-handler column transforms).
            from .plan.call_plan import CallReadPlan as _CallReadPlan
            if isinstance(plan, _CallReadPlan):
                for _fname, _fval in plan.routine.func_settings:
                    await conn.execute("SELECT set_config($1, $2, true)", _fname, _fval)
            row = await conn.fetchrow(main_q.sql, *main_q.params)
            if should_rollback:
                await conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
                await tx.rollback()
            else:
                await tx.commit()
        except BaseException:
            await tx.rollback()
            raise

    guc_headers = _decode_guc_headers(row.get("response_headers") if row else None)
    guc_status = _decode_guc_status(row.get("response_status") if row else None)

    if main_q.is_void:
        return ResultSet(table_total=None, query_total=0, body=b"",
                         guc_headers=guc_headers, guc_status=guc_status)

    page_total = int(row["page_total"]) if row else 0
    body_str = row["body"] if row else "[]"
    body = body_str.encode("utf-8") if isinstance(body_str, str) else bytes(body_str)
    inserted = (
        int(row["inserted"])
        if row and "inserted" in row.keys() and row["inserted"] is not None
        else None
    )
    table_total = (
        int(row["total_result_set"])
        if row and row.get("total_result_set") is not None
        else None
    )

    return ResultSet(
        table_total=table_total, query_total=page_total, body=body,
        inserted=inserted, guc_headers=guc_headers, guc_status=guc_status,
    )


__all__ = ["ResultSet", "main_tx"]