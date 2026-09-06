"""Payload parsing — port of ``src/PostgREST/ApiRequest/Payload.hs``.

Parses the request body for mutations. PostgREST preserves the raw JSON bytes
(the ``mutate`` SQL feeds them to ``json_to_recordset``) and records the column
keys present, so the planner knows which columns are being inserted/updated.

Phase 6 slice: ``application/json`` only (object or array of uniform-keyed
objects). CSV / url-encoded / raw bodies arrive later. The ``?columns=``
override (``RawJSON``) is deferred — we use the payload keys.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from ..error import ApiRequestError


@dataclass
class ProcessedJSON:
    """Port of ``data Payload = ProcessedJSON RequestBody (Set FieldName)``.

    ``urlencoded_params`` is set when the body was
    ``application/x-www-form-urlencoded`` (port of ``ProcessedUrlEncoded``) —
    the call plan reads RPC args from it directly instead of parsing ``raw``.
    """

    raw: bytes  # the original JSON bytes, fed to ``json_to_recordset``
    pay_keys: set[str]
    is_object: bool  # true if the body was a single JSON object (→ json_to_record)
    urlencoded_params: dict[str, str] | None = None


def get_payload(
    body: bytes,
    content_media_type: Any,
    qparams: Any,
    action_kind: Any,
    mutation: Any,
) -> tuple[ProcessedJSON | None, set[str]]:
    """Port of ``Payload.getPayload`` (slice: JSON + form-urlencoded).

    Returns ``(payload, columns)``. ``columns`` is the set of field names the
    planner should treat as the mutate columns (the payload keys, unless
    ``?columns=`` overrides — deferred). ``None`` payload for DELETE.
    """
    from .types import ActionKind, Mutation
    from urllib.parse import parse_qsl

    is_proc = action_kind is ActionKind.ROUTINE

    # DELETE has no body; only insert/update/inv parse a payload.
    if action_kind is ActionKind.RELATION_MUTATE and mutation is Mutation.DELETE:
        return None, set()

    if not body:
        # Empty body on an insert/update is an error in PostgREST.
        raise ApiRequestError("Empty or invalid json")

    # Form-urlencoded (port of ``MTUrlEncoded`` branch): for RPC, carry the
    # params as ``ProcessedUrlEncoded``; for relation mutate, JSON-encode them.
    mt = getattr(content_media_type, "lower", lambda: "")() if isinstance(content_media_type, str) else ""
    if "application/x-www-form-urlencoded" in (mt or ""):
        params = dict(parse_qsl(body.decode("utf-8"), keep_blank_values=True))
        keys = set(params.keys())
        if is_proc:
            return ProcessedJSON(raw=body, pay_keys=keys, is_object=True,
                                  urlencoded_params=params), keys
        import json as _json
        raw = _json.dumps(params).encode("utf-8")
        return ProcessedJSON(raw=raw, pay_keys=keys, is_object=True), keys

    try:
        parsed = json.loads(body)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ApiRequestError(f"Empty or invalid json: {exc}") from exc

    if isinstance(parsed, list):
        # Array: every element must be an object with uniform keys.
        if not parsed:
            return ProcessedJSON(raw=b"[]", pay_keys=set(), is_object=False), set()
        first = parsed[0]
        if not isinstance(first, dict):
            raise ApiRequestError("All object keys must match")
        keys = set(first.keys())
        for el in parsed[1:]:
            if not isinstance(el, dict) or set(el.keys()) != keys:
                raise ApiRequestError("All object keys must match")
        return ProcessedJSON(raw=body, pay_keys=keys, is_object=False), keys

    if isinstance(parsed, dict):
        return ProcessedJSON(raw=body, pay_keys=set(parsed.keys()), is_object=True), set(
            parsed.keys()
        )

    # Truncate scalars to an empty array (PostgREST behaviour).
    return ProcessedJSON(raw=b"[]", pay_keys=set(), is_object=False), set()


__all__ = ["ProcessedJSON", "get_payload"]