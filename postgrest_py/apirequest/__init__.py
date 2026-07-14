"""ApiRequest construction — port of ``src/PostgREST/ApiRequest.hs``.

``userApiRequest`` turns a raw HTTP request into the ``ApiRequest`` record the
pipeline consumes. This ports the helper functions that build it:

  - ``getResource``: ``[]`` → schema/OpenAPI root, ``[t]`` → relation,
    ``["rpc", n]`` → routine.
  - ``getAction``: HTTP method × resource → ``Action`` (read/mutate/routine).
  - ``getSchema``: ``Accept-Profile``/``Content-Profile`` header selects a
    schema, else the first ``db-schemas``.
  - ``getRanges``: top-level range = intersection of the ``Range`` header
    (GET only) and ``?limit``/``?offset``; ``?limit=0`` → empty (zero rows).

``userPreferences`` parses the ``Prefer:`` header (count/representation/
resolution/handling/tx/max-affected). Phase 2 subset: enough for reads + the
``Prefer-Applied`` header later.
"""

from __future__ import annotations

from fastapi import Request

from ..config import AppConfig
from ..error import ApiRequestError
from ..range_query import (
    NonnegRange,
    all_range,
    empty_range,
    has_limit_zero,
    parse_range_header,
    range_intersection,
)
from ..schemacache.identifiers import QualifiedIdentifier
from ..media_type import negotiate_media
from .preferences import Preferences, user_preferences
from .query_params import QueryParams, QPError, parse as parse_query_params
from .types import Action, ActionKind, InvokeMethod, Mutation


# ---------------------------------------------------------------------------
# Resource + action resolution — port of ``getResource`` / ``getAction``.
# ---------------------------------------------------------------------------


def _get_resource(conf: AppConfig, path_parts: list[str]) -> str:
    """Return a (resource-kind, name) — port of ``getResource``.

    Returns one of: ``("schema", "")``, ``("relation", name)``,
    ``("routine", name)``. Raises ``ApiRequestError`` on a bad path.
    """
    if not path_parts:
        # ``GET /`` → OpenAPI root (Phase 7). db-root-spec → routine (Phase 6).
        return ("schema", "")
    if len(path_parts) == 1:
        return ("relation", path_parts[0])
    if len(path_parts) == 2 and path_parts[0] == "rpc":
        return ("routine", path_parts[1])
    raise ApiRequestError(f"Could not parse the path {path_parts!r}")


def _get_action(resource_kind: str, name: str, schema: str, method: str) -> Action:
    """Port of ``getAction`` — method × resource → ``Action``."""
    qi = QualifiedIdentifier(schema=schema, name=name)
    m = method.upper()

    if resource_kind == "routine":
        if m in ("HEAD", "GET"):
            return Action(kind=ActionKind.ROUTINE, qi=qi,
                          invoke_method=InvokeMethod.INV_READ, is_head=(m == "HEAD"))
        if m == "POST":
            return Action(kind=ActionKind.ROUTINE, qi=qi, invoke_method=InvokeMethod.INV)
        if m == "OPTIONS":
            return Action(kind=ActionKind.INFO, qi=qi)
        raise ApiRequestError(f"Unsupported RPC method: {method}")

    if resource_kind == "relation":
        if m in ("HEAD", "GET"):
            return Action(kind=ActionKind.RELATION_READ, qi=qi, is_head=(m == "HEAD"))
        if m == "POST":
            return Action(kind=ActionKind.RELATION_MUTATE, qi=qi, mutation=Mutation.CREATE)
        if m == "PUT":
            return Action(kind=ActionKind.RELATION_MUTATE, qi=qi, mutation=Mutation.SINGLE_UPSERT)
        if m == "PATCH":
            return Action(kind=ActionKind.RELATION_MUTATE, qi=qi, mutation=Mutation.UPDATE)
        if m == "DELETE":
            return Action(kind=ActionKind.RELATION_MUTATE, qi=qi, mutation=Mutation.DELETE)
        if m == "OPTIONS":
            return Action(kind=ActionKind.INFO, qi=qi)
        raise ApiRequestError(f"Unsupported method: {method}")

    # schema root → OpenAPI (Phase 7). Read returns info here for the slice.
    if m in ("HEAD", "GET", "OPTIONS"):
        return Action(kind=ActionKind.ROOT, schema=schema, is_head=(m == "HEAD"))
    raise ApiRequestError(f"Unsupported method: {method}")


# ---------------------------------------------------------------------------
# Schema resolution — port of ``getSchema``.
# ---------------------------------------------------------------------------


def _get_schema(conf: AppConfig, headers: dict[str, str], method: str) -> tuple[str, bool]:
    """Port of ``getSchema`` — profile header or first ``db-schemas``.

    Returns ``(schema, negotiated_by_profile)``.
    """
    profile = None
    if method.upper() in ("POST", "PATCH", "PUT", "DELETE"):
        profile = headers.get("content-profile")
    else:
        profile = headers.get("accept-profile")
    if profile is not None:
        if profile not in conf.db_schemas:
            raise ApiRequestError(
                f"Unacceptable schema {profile!r}; allowed: {conf.db_schemas}"
            )
        return (profile, True)
    default = conf.db_schemas[0] if conf.db_schemas else ""
    return (default, len(conf.db_schemas) != 1)


# ---------------------------------------------------------------------------
# Ranges — port of ``getRanges``.
# ---------------------------------------------------------------------------


def _get_ranges(method: str, qparams: QueryParams, headers: dict[str, str]) -> NonnegRange:
    """Port of ``getRanges`` — top-level range = Range header (GET) ∩ ?limit."""
    # Range header is honoured only for GET (RFC: ignore for other methods).
    header_range = (
        parse_range_header(headers.get("range")) or all_range
        if method.upper() == "GET"
        else all_range
    )
    limit_range = qparams.ranges.get("limit", all_range)
    effective = range_intersection(header_range, limit_range)
    # ``?limit=0`` is special-cased to the (empty) zero range.
    if has_limit_zero(limit_range):
        effective = empty_range
    if effective.lower is not None and effective.upper is not None and effective.lower > effective.upper:
        # empty (and not the limit-zero case) → invalid range
        if not has_limit_zero(limit_range):
            raise ApiRequestError("Invalid range: lower bound greater than upper")
    # PUT cannot carry a top-level range.
    if method.upper() == "PUT" and effective != all_range:
        raise ApiRequestError("PUT does not allow a limit/offset/range")
    return effective


# ---------------------------------------------------------------------------
# Public entry points.
# ---------------------------------------------------------------------------


def user_bearer_auth(headers: dict[str, str]) -> bytes | None:
    """Port of ``userBearerAuth`` — extract the Bearer token from Authorization."""
    auth = headers.get("authorization")
    if not auth:
        return None
    if auth.lower().startswith("bearer "):
        return auth[7:].encode()
    return None


def user_api_request(
    conf: AppConfig, prefs: Preferences, request: Request, body: bytes
) -> Action:  # type: ignore[return-value]
    """Port of ``userApiRequest``. Returns an ``ApiRequest`` (see types.py)."""
    from .types import ApiRequest  # late import to avoid a cycle

    method = request.method.upper()
    # Lowercased header map (Haskell folds case on header keys).
    headers = {k.lower(): v for k, v in request.headers.items()}
    path_parts = [p for p in request.url.path.split("/") if p != ""]

    resource_kind, name = _get_resource(conf, path_parts)
    schema, negotiated = _get_schema(conf, headers, method)
    action = _get_action(resource_kind, name, schema, method)

    is_rpc_read = action.kind == ActionKind.ROUTINE and action.invoke_method is InvokeMethod.INV_READ
    try:
        qparams = parse_query_params(is_rpc_read, request.url.query)
    except QPError as exc:
        # Query-string parse failure (bad operator, malformed select, …) →
        # PGRST100 (400), mirroring ``Error.QueryParamError``.
        raise ApiRequestError(exc.message, details=exc.hint)
    top_range = _get_ranges(method, qparams, headers)

    # Parse the body for mutations / RPC POST (port of ``getPayload`` in ``ApiRequest.hs``).
    from .payload import get_payload
    payload = None
    if action.kind == ActionKind.RELATION_MUTATE:
        payload, _cols = get_payload(body, request.headers.get('content-type', ''), qparams, action.kind, action.mutation)
    elif (
        action.kind == ActionKind.ROUTINE
        and action.invoke_method is InvokeMethod.INV
        and body
    ):
        payload, _cols = get_payload(body, request.headers.get('content-type', ''), qparams, action.kind, Mutation.CREATE)

    return ApiRequest(
        action=action,
        method=method,
        path=request.url.path,
        raw_query=request.url.query if request.url.query else "",
        qi=action.qi or QualifiedIdentifier(schema="", name=""),
        is_head=action.is_head,
        range_=top_range,
        query_params=qparams,
        preferences=prefs,
        columns=qparams.columns,
        payload=payload,
        schema=schema,
        negotiated_by_profile=negotiated,
        accepted_media=negotiate_media(headers.get("accept")),
    )


__all__ = ["user_api_request", "user_bearer_auth", "user_preferences"]