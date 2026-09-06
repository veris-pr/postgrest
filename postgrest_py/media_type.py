"""Media types — minimal port of ``src/PostgREST/MediaType.hs``.

Phase 2/7 slice: default JSON + CSV output + the OpenAPI root media type. The
full enum (vendored singular/array JSON, plan formats, geo+json) and the RFC
content negotiation with quality factors arrive later.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MediaType:
    """A media type the API can produce/consume."""

    mime: str
    is_json: bool = True


MT_APPLICATION_JSON = MediaType("application/json; charset=utf-8")
MT_TEXT_CSV = MediaType("text/csv; charset=utf-8", is_json=False)
MT_OPENAPI = MediaType("application/openapi+json; charset=utf-8")


def to_mime(mt: MediaType) -> str:
    return mt.mime


def negotiate_media(accept: str | None) -> MediaType:
    """Slice content negotiation: pick the first accepted media type.

    PostgREST's full negotiator (``Plan/Negotiate.hs``) honours quality factors
    and the vendored JSON variants; here we recognise ``text/csv`` and fall back
    to JSON (the default). ``*/*`` and ``application/json`` → JSON.
    """
    if not accept:
        return MT_APPLICATION_JSON
    # Split on commas, strip q-factors, first match wins (RFC order).
    for part in accept.split(","):
        name = part.split(";")[0].strip().lower()
        if name == "text/csv":
            return MT_TEXT_CSV
        if name in ("*/*", "application/json", "application/vnd.pgrst.object+json",
                    "application/vnd.pgrst.object+json;nulls=stripped"):
            return MT_APPLICATION_JSON
    return MT_APPLICATION_JSON


__all__ = ["MediaType", "MT_APPLICATION_JSON", "MT_OPENAPI", "MT_TEXT_CSV",
           "negotiate_media", "to_mime"]