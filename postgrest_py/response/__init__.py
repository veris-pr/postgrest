"""Response — port of ``src/PostgREST/Response.hs``.

``action_response`` turns the executed ``ResultSet`` into a ``PgrstResponse``
(status, headers, body) and applies the GUC ``response.headers``/``response.status``
overrides (port of ``overrideStatusHeaders``): the status is replaced if the
function set ``response.status``; the headers are extended with
``response.headers`` entries whose name isn't already present.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..apirequest.types import ActionKind, ApiRequest, Mutation
from ..config import AppConfig
from ..main_tx import ResultSet
from ..media_type import to_mime
from ..plan.call_plan import CallReadPlan
from ..plan.mutate_plan import Insert, MutateReadPlan
from ..plan.read_plan import WrappedReadPlan
from ..range_query import range_status_header, content_range_h

def _canonical_query(raw_query: str) -> str:
    """Port of ``qsCanonical`` — the canonical query string for the
    ``Content-Location`` header. Params are URL-encoded (RFC 3986 unreserved
    only: ``A-Za-z0-9-_.~``), same-key values joined with a literal ``,``,
    then sorted by key. Mirrors ``HTTP.urlEncodeVars . sortOn fst``.
    """
    from urllib.parse import parse_qsl, quote
    if not raw_query:
        return ""
    groups: dict[str, list[str]] = {}
    for k, v in parse_qsl(raw_query, keep_blank_values=True):
        groups.setdefault(k, []).append(v)
    parts = []
    for k in sorted(groups):
        vals = ",".join(quote(v, safe="") for v in groups[k])
        parts.append(f"{quote(k, safe='')}={vals}")
    return "&".join(parts)




@dataclass
class PgrstResponse:
    """Port of ``data PgrstResponse``."""

    status: int
    headers: list[tuple[str, str]]
    body: bytes


def _apply_guc(result: ResultSet, status: int, headers: list[tuple[str, str]]
               ) -> tuple[int, list[tuple[str, str]]]:
    """Port of ``overrideStatusHeaders`` — apply response.status/headers GUCs."""
    final_status = result.guc_status if result.guc_status is not None else status
    # Add GUC headers whose name isn't already present (case-insensitive).
    present = {name.lower() for name, _ in headers}
    final_headers = list(headers)
    for name, value in result.guc_headers:
        if name.lower() not in present:
            final_headers.append((name, value))
            present.add(name.lower())
    return final_status, final_headers


def _mutate_content_range(mutation, query_total: int, prefer_count) -> str:
    """Port of ``Response.hs`` mutate Content-Range: Create/Delete → ``1 0``
    (empty range → ``*/*``); Update → ``0 (n-1)``; with ``count=exact`` the
    total is appended."""
    from ..apirequest.types import Mutation
    total = query_total if prefer_count == "exact" else None
    if mutation is Mutation.UPDATE:
        return content_range_h(0, query_total - 1, total)
    return content_range_h(1, 0, total)

def _read_response(result, plan: WrappedReadPlan, api_req, conf) -> PgrstResponse:
    status, content_range = range_status_header(
        api_req.range_, result.query_total, result.table_total
    )
    headers = [
        ("Content-Range", content_range),
        ("Content-Location", f"/{plan.qi.name}" + (f"?{_canonical_query(api_req.raw_query)}" if _canonical_query(api_req.raw_query) else "")),
        ("Content-Type", to_mime(plan.media)),
    ]
    body = b"" if plan.headers_only else result.body
    if not plan.headers_only:
        headers.append(("Content-Length", str(len(body))))
    status, headers = _apply_guc(result, status, headers)
    return PgrstResponse(status=status, headers=headers, body=body)


def _mutate_response(result, plan: MutateReadPlan, api_req, conf) -> PgrstResponse:
    prefs = api_req.preferences
    rep = getattr(prefs, "representation", None)
    mutation = api_req.action.mutation
    is_insert = mutation in (Mutation.CREATE, Mutation.SINGLE_UPSERT)
    is_upsert = isinstance(plan.mutate, Insert) and (plan.mutate.on_conflict or plan.mutate.where_)

    if rep == "headers-only" and is_insert:
        return PgrstResponse(201, [], b"")

    if is_upsert:
        inserted = result.inserted or 0
        if rep == "representation":
            status = 201 if inserted > 0 else 200
            body = b"" if plan.headers_only else result.body
            headers = [
                ("Content-Range", _mutate_content_range(mutation, result.query_total, getattr(prefs, "count", None))),
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ]
            status, headers = _apply_guc(result, status, headers)
            return PgrstResponse(status, headers, body)
        # Upsert without representation: 201 if inserted else 200, with
        # Content-Range (port of ``Response.hs`` upsertStatus + contentRangeH).
        status = 201 if (result.inserted or 0) > 0 else 200
        headers = [("Content-Range", _mutate_content_range(mutation, result.query_total, getattr(prefs, "count", None)))]
        status, headers = _apply_guc(result, status, headers)
        return PgrstResponse(status, headers, b"")

    if rep == "representation":
        status = 201 if mutation is Mutation.CREATE else 200
        body = b"" if plan.headers_only else result.body
        headers = [
            ("Content-Range", _mutate_content_range(mutation, result.query_total, getattr(prefs, "count", None))),
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ]
        status, headers = _apply_guc(result, status, headers)
        return PgrstResponse(status, headers, body)
    status = 201 if mutation is Mutation.CREATE else 204
    status, headers = _apply_guc(result, status, [])
    return PgrstResponse(status, headers, b"")


def _call_response(result, plan: CallReadPlan, api_req, conf) -> PgrstResponse:
    if plan.routine.returns_void:
        status, headers = _apply_guc(result, 204, [])
        return PgrstResponse(status, headers, b"")
    status, content_range = range_status_header(
        api_req.range_, result.query_total, result.table_total
    )
    body = b"" if plan.headers_only else result.body
    headers = [
        ("Content-Range", content_range),
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ]
    status, headers = _apply_guc(result, status, headers)
    return PgrstResponse(status, headers, body)


def action_response(
    result: ResultSet,
    plan,
    api_req: ApiRequest,
    versions: tuple[str, str],
    conf: AppConfig,
    scache,
) -> PgrstResponse:
    """Port of ``Response.actionResponse`` — dispatches read / mutate / call."""
    if api_req.action.kind is ActionKind.RELATION_MUTATE:
        return _mutate_response(result, plan, api_req, conf)
    if api_req.action.kind is ActionKind.ROUTINE:
        return _call_response(result, plan, api_req, conf)
    return _read_response(result, plan, api_req, conf)


__all__ = ["PgrstResponse", "action_response"]