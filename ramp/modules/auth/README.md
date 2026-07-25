# auth

**Ports:** [`Auth.hs`](../../../src/PostgREST/Auth.hs) ·
[`Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs) (125) ·
[`Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs) (115) ·
[`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs) · plus
[`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) (218, the cache underneath)
**Phase:** 8 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/auth/README.md`](../../docs/auth/README.md)

---

## What this module is

Stage 1, and the first thing that happens to a request. ~300 lines: the smallest
security-critical module in the project, and the one where the reading matters more than
the code.

```
   Authorization: Bearer <token>
            │
            ▼
   decode header ──── kid? ──▶ select key from the JWK set
            │
            ▼
   verify signature   ← the algorithm comes from CONFIG, not from the token
            │
            ▼
   validate claims    exp, nbf, aud
            │
            ▼
   extract role       via JSPath (jwt-role-claim-key), e.g. `.app.role`
            │
            ▼
   AuthResult{role, claims}  ──▶ phase 6 sets these as transaction GUCs
```

Everything phase 6 built rests on this producing the right role. Until now the claims
were a stub; this is where they become real.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`types.py`](../../pyrest/auth/types.py) | `Auth/Types.hs` | `AuthResult` and the claim vocabulary. Delegable |
| [`../runtime/sieve.py`](../../pyrest/runtime/sieve.py) | `Cache/Sieve.hs` | SIEVE eviction policy. Built here because the JWT cache needs it |
| [`jwt.py`](../../pyrest/auth/jwt.py) | `Auth/Jwt.hs` | Decode and verify. **Not delegable** |
| [`jwt_cache.py`](../../pyrest/auth/jwt_cache.py) | `Auth/JwtCache.hs` | Verified-token cache, evicted on expiry |
| [`__init__.py`](../../pyrest/auth/__init__.py) | `Auth.hs` | `get_auth_result` |

## Key concepts to carry over

**Never trust the token's `alg` header to select the verification algorithm.** This is
*the* JWT vulnerability class: a token claiming `alg: none`, or claiming `HS256` when the
server expects `RS256` so the public key gets used as an HMAC secret. The algorithm comes
from configuration. PyJWT requires you to pass `algorithms=` explicitly for exactly this
reason — pass it, and never derive it from the token.

**What is cached is a verification result, not an authorization decision.** Caching
"this token's signature is valid and its claims are X" is safe because the token is
immutable and the entry expires with `exp`. Caching "this user may read this row" would
not be, because the underlying permissions can change. The distinction is the subject of
this module's second explanation doc, and being able to state it is the point.

**The cache is keyed on the raw token.** Not on the claims, not on a hash of the user —
on the exact bytes, because that is what makes the cached verification sound.

**SIEVE is the eviction policy.** [`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs)
is 218 lines implementing a specific published algorithm. Port the policy, not an LRU
approximation, if you want the eviction observations in phase 11 to match.

**The role claim is addressed by JSPath.** `jwt-role-claim-key` accepts `.a.b[0]`, so
the role can live anywhere in a nested claim structure — which is what makes PostgREST
work with third-party identity providers whose token shapes it does not control.

**No JWT secret configured is a valid configuration.** The server then runs everything as
the anonymous role. `NoJwtSecretSpec.hs` exists.

## Parity traps

- **Expired, not-yet-valid, wrong audience, wrong signature, malformed** each produce a
  distinct `PGRST3xx` code and message. Five cases, five codes.
- **A missing `Authorization` header is not an error** — it means the anonymous role.
- **`Bearer` is case-insensitive**, and whitespace handling around the token matters.
- **Asymmetric keys** — RS and ES families, plus JWK sets with multiple keys and `kid`
  selection. `AsymmetricJwtSpec.hs` covers this.
- **A binary (base64-encoded) secret** is a supported configuration —
  `BinaryJwtSecretSpec.hs`.
- **Audience validation is conditional** on `jwt-aud` being configured.
- **Cache hit and miss are observable** via `JwtCacheLookup` in phase 11, and upstream
  has a dedicated `JwtCacheSpec.hs` plus observability tests.
- **Clock skew.** Check whether upstream allows any leeway on `exp`/`nbf`; do not
  introduce leeway it does not have.

## Deliberately deferred

| Thing | To |
|---|---|
| `jwt-secret` etc. coming from real config | phase 9 — hardcode with `TODO(phase 9)` |
| `JwtCacheLookup` / `JwtCacheEviction` observations | phase 11 |
| Cache size limits from config | phase 9 |
