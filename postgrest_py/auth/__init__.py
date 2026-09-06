"""Auth — port of ``src/PostgREST/Auth.hs``.

``get_auth_result`` is the single entry point: given the request's bearer
token, return the ``AuthResult`` (role + claims) used to set the transaction
role + ``request.jwt.claims`` GUC. With no ``Authorization`` header it returns
the configured anonymous role (or raises ``JwtTokenRequired`` if there is none);
with a token it verifies the JWT (Phase 8) and extracts the role claim.

A simple JWT cache (port of ``Auth/JwtCache``) avoids re-verifying repeated
tokens when ``jwt-cache-max-entries`` > 0; ``clear_jwt_cache`` invalidates it
(on secret reload).
"""

from __future__ import annotations

from .. import app_state as _app_state
from .jwt import get_auth_result as _get_auth_result
from .types import AuthResult

#: ``token → AuthResult`` cache (Phase 8 slice; no TTL eviction — cleared on
#: secret reload via ``clear_jwt_cache``).
_jwt_cache: dict[bytes, AuthResult] = {}


def get_auth_result(state: _app_state.AppState, token: bytes | None) -> AuthResult:
    """Port of ``Auth.getAuthResult`` — with a JWT cache (``JwtCache.lookup``)."""
    conf = _app_state.get_config(state)
    now = _app_state.get_time(state)

    if token is not None and conf.jwt_cache_max_entries and token in _jwt_cache:
        return _jwt_cache[token]

    result = _get_auth_result(conf, now, token)

    if token is not None and conf.jwt_cache_max_entries:
        # Bounded by max-entries (drop oldest when full).
        if len(_jwt_cache) >= conf.jwt_cache_max_entries and _jwt_cache:
            _jwt_cache.pop(next(iter(_jwt_cache)))
        _jwt_cache[token] = result
    return result


def clear_jwt_cache() -> None:
    """Invalidate the JWT cache (port of ``JwtCache.update`` on secret change)."""
    _jwt_cache.clear()


__all__ = ["clear_jwt_cache", "get_auth_result"]