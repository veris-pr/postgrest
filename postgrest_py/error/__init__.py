"""Errors — port of ``src/PostgREST/Error/Types.hs`` + ``Error.hs``.

Haskell models every failure as a value of the ``Error`` ADT, which
``Error.errorResponseFor`` maps to an HTTP response (status, PGRST code, JSON
body, headers). This slice uses a small exception hierarchy with ``code``/
``status``/``message`` attributes; ``app.py`` converts these to HTTP responses.

The PGRST codes + HTTP statuses mirror ``Error.hs``:
  - ``ApiRequestError``     → PGRST1XX (400)
  - ``SchemaCacheError``    → PGRST2XX (404 for unknown table)
  - ``AggregatesNotAllowed``→ PGRST123 (400)
  - ``JwtSecretMissing``    → PGRST300 (500)
  - ``JwtDecodeErr``        → PGRST301 (401)
  - ``JwtTokenRequired``    → PGRST302 (401)
  - ``JwtClaimsErr``        → PGRST303 (401)

Phase 7 ports the full ADT (every ``ApiRequestError``/``PgError`` variant) and
the exact JSON shape + headers (``WWW-Authenticate`` on JWT errors, etc.).
"""

from __future__ import annotations

from typing import Any


class PostgrestError(Exception):
    """Base for all pipeline failures (port of ``data Error``)."""

    code: str = "PGRST500"
    status: int = 500
    default_message: str = ""

    def __init__(self, message: str | None = None, details: Any = None) -> None:
        self.message = message if message is not None else self.default_message
        self.details = details
        super().__init__(self.message)
        # JWT errors (PGRST3XX) carry a ``WWW-Authenticate`` header (port of
        # ``invalidTokenHeader``/``requiredTokenHeader``).
        self.headers: list[tuple[str, str]] = []


# --- API request errors (PGRST1XX) ------------------------------------------


class ApiRequestError(PostgrestError):
    code = "PGRST100"
    status = 400


class AggregatesNotAllowed(ApiRequestError):
    """Port of ``ApiRequestError.AggregatesNotAllowed`` (PGRST123)."""

    code = "PGRST123"
    default_message = "Use of aggregate functions is not allowed"


# --- Schema cache errors (PGRST2XX) ----------------------------------------


class SchemaCacheError(PostgrestError):
    code = "PGRST205"
    status = 404


class NoRelBetween(SchemaCacheError):
    """Port of ``SchemaCacheError.NoRelBetween`` (PGRST200) — no FK for an embed."""

    code = "PGRST200"
    status = 400

    def __init__(self, message=None, details=None, pgrst_hint=None):
        super().__init__(message, details)
        self.hint = pgrst_hint


class NoRpc(SchemaCacheError):
    """Port of ``SchemaCacheError.NoRpc`` (PGRST202) — function not found."""

    code = "PGRST202"


class NotEmbedded(ApiRequestError):
    """Port of ``ApiRequestError.NotEmbedded`` (PGRST108) — a filter/order/limit
    referenced an embed path that isn't in the ``select`` (or, with
    ``url-use-legacy-target-names`` off, referenced a relation name that has an
    alias). ``hint_pair`` is ``(relName, alias)`` when a legacy match exists."""

    code = "PGRST108"
    default_message = "is not an embedded resource in this request"

    def __init__(self, resource: str, hint_pair: tuple[str, str] | None = None) -> None:
        msg = f"'{resource}' is not an embedded resource in this request"
        if hint_pair is not None:
            details = "Target names are not allowed in filters if they have an alias"
            hint = f"Change '{hint_pair[0]}' to '{hint_pair[1]}' in filters, orders or limits."
        else:
            details = None
            hint = f"Verify that '{resource}' is included in the 'select' query parameter."
        super().__init__(msg, details=details)
        self.hint = hint


class AmbiguousRelBetween(SchemaCacheError):
    """Port of ``SchemaCacheError.AmbiguousRelBetween`` (PGRST201, 300) —
    multiple FK relationships match an embed; the candidate rels go in
    ``details`` (port of ``compressedRel``)."""

    code = "PGRST201"
    status = 300

    def __init__(self, parent: str, child: str, rels: list | None = None) -> None:
        self.hint = None
        if rels:
            details = [compressed_rel(r) for r in rels]
            hints = ", ".join(sorted({r.constraint_name for r in rels}))
            self.hint = f"Try changing '{child}' to one of the following: {hints}. Find the desired relationship in the 'details' key."
        else:
            details = None
        super().__init__(
            f"Could not embed because more than one relationship was found for '{parent}' and '{child}'",
            details=details,
        )


def compressed_rel(rel) -> dict:
    """Port of ``Error.compressedRel`` — a candidate relationship summary."""
    from ..schemacache.relationship import Cardinality
    fmt = lambda els: "(" + ", ".join(str(e) for e in els) + ")"
    cons = rel.constraint_name
    ocols = [c for c, _ in rel.rel_columns]
    fcols = [fc for _, fc in rel.rel_columns]
    card = rel.cardinality
    if card is Cardinality.M2O:
        out_card = "many-to-one"
        rel_str = f"{cons} using {rel.rel_table.name}{fmt(ocols)} and {rel.rel_foreign_table.name}{fmt(fcols)}"
    elif card is Cardinality.O2M:
        out_card = "one-to-many"
        rel_str = f"{cons} using {rel.rel_table.name}{fmt(ocols)} and {rel.rel_foreign_table.name}{fmt(fcols)}"
    elif card is Cardinality.O2O:
        out_card = "one-to-one"
        rel_str = f"{cons} using {rel.rel_table.name}{fmt(ocols)} and {rel.rel_foreign_table.name}{fmt(fcols)}"
    else:  # M2M
        jun = rel.junction
        out_card = "many-to-many"
        rel_str = (f"{jun.table.name} using {jun.cons_source}{fmt([c for _, c in jun.cols_source])} "
                   f"and {jun.cons_target}{fmt([c for _, c in jun.fcols])}")
    out = {"cardinality": out_card, "embedding": f"{rel.rel_table.name} with {rel.rel_foreign_table.name}", "relationship": rel_str}
    return out


class AmbiguousRpc(ApiRequestError):
    """Port of ``ApiRequestError.AmbiguousRpc`` (PGRST203, 300) — multiple
    overloaded functions match the call signature."""

    code = "PGRST203"
    status = 300
    default_message = "Could not choose the best candidate function"

    def __init__(self, routines: list | None = None) -> None:
        if routines:
            cands = ", ".join(
                f"{r.qi.schema}.{r.qi.name}("
                + ", ".join(f"{p.name} => {p.param_type}" for p in r.params)
                + ")"
                for r in routines
            )
            msg = f"Could not choose the best candidate function between: {cands}"
        else:
            msg = self.default_message
        super().__init__(msg, details=None)
        self.hint = "Try renaming the parameters or the function itself in the database so function overloading can be resolved"



# --- JWT errors (PGRST3XX) -------------------------------------------------


class JwtError(PostgrestError):
    pass


class JwtSecretMissing(JwtError):
    code = "PGRST300"
    status = 500
    default_message = "Server lacks JWT secret"


class JwtDecodeErr(JwtError):
    """Port of ``JwtDecodeError`` (PGRST301, 401). Message is set per-cause."""

    code = "PGRST301"
    status = 401

    def __init__(self, message=None, details=None):
        super().__init__(message, details)
        self.headers = [("WWW-Authenticate", 'Bearer error="invalid_token", error_description="' + (message or "") + '"')]


class JwtTokenRequired(JwtError):
    code = "PGRST302"
    status = 401
    default_message = "Anonymous access is disabled"

    def __init__(self, message=None, details=None):
        super().__init__(message, details)
        self.headers = [("WWW-Authenticate", "Bearer")]


class JwtClaimsErr(JwtError):
    """Port of ``JwtClaimsError`` (PGRST303, 401). Message is set per-cause."""

    code = "PGRST303"
    status = 401

    def __init__(self, message=None, details=None):
        super().__init__(message, details)
        self.headers = [("WWW-Authenticate", 'Bearer error="invalid_token", error_description="' + (message or "") + '"')]


def error_response(err: PostgrestError) -> dict[str, Any]:
    """Slice stand-in for ``Error.errorResponseFor`` — JSON body shape.

    Field order matches PostgREST: code, details, hint, message.
    """
    return {"code": err.code, "details": err.details, "hint": getattr(err, "hint", None), "message": err.message}


__all__ = [
    "AggregatesNotAllowed",
    "ApiRequestError",
    "JwtClaimsErr",
    "JwtDecodeErr",
    "JwtError",
    "JwtSecretMissing",
    "JwtTokenRequired",
    "AmbiguousRpc",
    "NoRelBetween",
    "NoRpc",
    "NotEmbedded",
    "PostgrestError",
    "SchemaCacheError",
    "error_response",
]