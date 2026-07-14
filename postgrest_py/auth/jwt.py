"""JWT — port of ``src/PostgREST/Auth/Jwt.hs``.

Verifies a Bearer JWT and extracts the role claim into an ``AuthResult``. The
slice handles the common case: HS256/HS384/HS512 with a symmetric secret (the
spec/io tests use ``jwt.encode(claims, secret)``). RS/ES (JWK set), the JWT
cache, and ``request.jwt.claim.*`` GUCs (for RLS) arrive with the full Phase 8.

Error mapping mirrors ``Error.hs``:
  - empty/short/bad-signature/algorithm → ``JwtDecodeErr`` (PGRST301, 401)
  - expired/not-yet-valid/iat-future/audience → ``JwtClaimsErr`` (PGRST303, 401)
  - secret missing → ``JwtSecretMissing`` (PGRST300, 500)
"""

from __future__ import annotations

import base64
import time as _time

import jwt
from jwt.exceptions import (
    DecodeError,
    ExpiredSignatureError,
    ImmatureSignatureError,
    InvalidAlgorithmError,
    InvalidAudienceError,
    InvalidIssuedAtError,
    InvalidSignatureError,
    InvalidTokenError,
)

from ..config import AppConfig
from ..error import JwtClaimsErr, JwtDecodeErr, JwtSecretMissing, JwtTokenRequired
from .types import AuthResult

#: Allowed clock skew in seconds (port of ``allowedSkewSeconds``).
_LEEWAY = 30
#: Symmetric algorithms accepted for a string secret.
_HS_ALGS = ["HS256", "HS384", "HS512"]
#: Asymmetric algorithms accepted for a JWK (RS/ES). The exact algorithm is
#: taken from each JWK's ``alg`` field; this is the fallback set.
_ASYM_ALGS = ["RS256", "RS384", "RS512", "ES256", "ES384", "ES512", "EdDSA"]


def _jwk_keys(secret: bytes) -> list:
    """Port of ``Config.parseSecret`` JWK branches — parse ``secret`` as a JWK
    set (``{"keys":[...]}``) or a single JWK (``{"kty":...}``). Returns a list of
    ``jwt.PyJWK`` keys, or ``[]`` when ``secret`` is a plain symmetric secret.
    """
    import json as _json
    if not secret or secret[0:1] != b"{":
        return []
    try:
        obj = _json.loads(secret)
    except (ValueError, _json.JSONDecodeError):
        return []
    if not isinstance(obj, dict):
        return []
    keys = obj.get("keys")
    jwks = keys if isinstance(keys, list) else [obj]
    out = []
    for k in jwks:
        if not isinstance(k, dict):
            continue
        try:
            out.append(jwt.PyJWK.from_dict(k))
        except Exception:  # noqa: BLE001 — skip malformed keys
            continue
    return out


def _claims_msg(exc: Exception) -> str:
    if isinstance(exc, ExpiredSignatureError):
        return "JWT expired"
    if isinstance(exc, ImmatureSignatureError):
        return "JWT not yet valid"
    if isinstance(exc, InvalidAudienceError):
        return "JWT not in audience"
    if isinstance(exc, InvalidIssuedAtError):
        return "JWT issued at future time"
    return str(exc)


def _decode_symmetric(token_str: str, secret: bytes, conf: AppConfig) -> dict:
    """HS256/384/512 verification with the symmetric secret."""
    try:
        return jwt.decode(
            token_str, secret, algorithms=_HS_ALGS,
            audience=conf.jwt_aud or None, leeway=_LEEWAY,
            options={"verify_exp": True, "verify_nbf": True, "verify_aud": bool(conf.jwt_aud)},
        )
    except ExpiredSignatureError as exc:
        raise JwtClaimsErr("JWT expired") from exc
    except ImmatureSignatureError as exc:
        raise JwtClaimsErr("JWT not yet valid") from exc
    except InvalidAudienceError as exc:
        raise JwtClaimsErr("JWT not in audience") from exc
    except InvalidIssuedAtError as exc:
        raise JwtClaimsErr("JWT issued at future time") from exc
    except InvalidAlgorithmError as exc:
        raise JwtDecodeErr("Wrong or unsupported encoding algorithm") from exc
    except (InvalidSignatureError, DecodeError, InvalidTokenError) as exc:
        # Symmetric signature/decode failure → BadCrypto (port of ``BadCrypto``).
        raise JwtDecodeErr("JWT cryptographic operation failed") from exc


def _decode_asymmetric(token_str: str, jwks: list, conf: AppConfig) -> dict:
    """RS/ES verification via a JWK set (port of ``parseAndDecodeClaims``).

    Tries each JWK with its declared algorithm (or the asymmetric fallback set);
    the first to verify wins. Claim errors propagate as ``JwtClaimsErr``;
    signature/algorithm errors fall through to ``JwtDecodeErr`` if no key
    verifies.
    """
    claims_err: JwtClaimsErr | None = None
    for pyjwk in jwks:
        alg = getattr(pyjwk, "algorithm_name", None) or "RS256"
        try:
            return jwt.decode(
                token_str, key=pyjwk.key, algorithms=[alg, *_ASYM_ALGS],
                audience=conf.jwt_aud or None, leeway=_LEEWAY,
                options={"verify_exp": True, "verify_nbf": True, "verify_aud": bool(conf.jwt_aud)},
            )
        except (ExpiredSignatureError, ImmatureSignatureError, InvalidAudienceError,
                InvalidIssuedAtError) as exc:
            if claims_err is None:
                claims_err = JwtClaimsErr(_claims_msg(exc))
        except (InvalidSignatureError, DecodeError, InvalidAlgorithmError, InvalidTokenError):
            continue
    if claims_err is not None:
        raise claims_err
    raise JwtDecodeErr("No suitable key or wrong key type",
                      details="None of the keys was able to decode the JWT")


def _secret_bytes(conf: AppConfig) -> bytes | None:
    """Resolve ``jwt-secret`` to bytes — plain string, ``@file`` / ``@/dev/stdin``
    or base64. Reads raw bytes (no stripping — the secret may include a trailing
    newline, which must match the bytes used to sign the token).
    """
    import sys
    secret = conf.jwt_secret
    if secret is None:
        return None
    if secret.startswith("@"):
        path = secret[1:]
        if path in ("/dev/stdin", ""):
            return sys.stdin.buffer.read()
        with open(path, "rb") as fh:
            raw = fh.read()
    else:
        raw = secret.encode("utf-8")
    if conf.jwt_secret_is_base64:
        try:
            raw = base64.b64decode(raw)
        except (ValueError, base64.binascii.Error) as exc:  # type: ignore[attr-defined]
            raise JwtDecodeErr("JWT cryptographic operation failed") from exc
    return raw


def _evaluate_jspath(claims: dict, jspath: str):
    """Evaluate the role-claim-key JSPath — slice supports ``.a.b`` dotted
    access (port of ``Config/JSPath.evaluateJSPath``)."""
    if not jspath:
        return None
    text = jspath[1:] if jspath.startswith(".") else jspath
    if not text:
        return None
    cur: object = claims
    for part in text.split("."):
        if part == "":
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
        if cur is None:
            return None
    return cur


def parse_claims(conf: AppConfig, now: float, token: bytes | None) -> AuthResult:
    """Port of ``Auth.Jwt.parseClaims`` (+ ``getAuthResult``)."""
    anon = conf.db_anon_role or ""

    # No Authorization header → anonymous (claims empty) if an anon role is
    # configured; else anonymous access is disabled (PGRST302).
    if token is None:
        if anon:
            return AuthResult(role=anon, claims={})
        raise JwtTokenRequired()

    if token == b"":
        raise JwtDecodeErr("Empty JWT is sent in Authorization header")

    secret = _secret_bytes(conf)
    if secret is None:
        # Token sent but no secret configured → can't verify (PGRST300).
        raise JwtSecretMissing()

    token_str = token.decode("utf-8", errors="replace")
    parts = token_str.split(".")
    if len(parts) != 3:
        raise JwtDecodeErr(f"Expected 3 parts in JWT; got {len(parts)}")

    jwks = _jwk_keys(secret)
    if jwks:
        claims = _decode_asymmetric(token_str, jwks, conf)
    else:
        claims = _decode_symmetric(token_str, secret, conf)

    # iat-in-future check (PyJWT doesn't enforce this; PostgREST does, with skew).
    iat = claims.get("iat")
    if iat is not None and isinstance(iat, (int, float)) and iat > now + _LEEWAY:
        raise JwtClaimsErr("JWT issued at future time")

    # role from the role-claim-key JSPath, falling back to the anon role.
    role_val = _evaluate_jspath(claims, conf.jwt_role_claim_key)
    if isinstance(role_val, str):
        role = role_val
    elif role_val is None:
        role = anon
    else:
        role = str(role_val)

    return AuthResult(role=role, claims=claims)


def get_auth_result(conf: AppConfig, now: float, token: bytes | None) -> AuthResult:
    """Port of ``Auth.getAuthResult`` — thin wrapper around ``parse_claims``."""
    return parse_claims(conf, now, token)


__all__ = ["get_auth_result", "parse_claims"]