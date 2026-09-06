"""Auth result type — port of ``src/PostgREST/Auth/Types.hs``.

``AuthResult`` is what authentication produces: the database role to impersonate
for the request and the decoded JWT claims. For the Phase 0 slice there is no
JWT yet — ``Auth.getAuthResult`` just returns the configured anonymous role.
Phase 8 ports ``Auth/Jwt.hs`` (HS/RS verify, JWK set, claim validation) and the
JWT cache.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AuthResult:
    """Port of ``data AuthResult``."""

    role: str
    claims: dict = field(default_factory=dict)


__all__ = ["AuthResult"]