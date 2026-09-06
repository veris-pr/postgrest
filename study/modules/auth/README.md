# auth — token to role

**Covers:** [`Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs) (125) ·
[`Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs) (115) ·
[`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs) (60) ·
[`Auth.hs`](../../../src/PostgREST/Auth.hs) (34) ·
[`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs) (15) — 349 LOC
**Phase:** 8

The smallest module group in the study, and one of two where a mistake is a
vulnerability rather than a bug. Its entire job is producing:

```haskell
data AuthResult = AuthResult
  { authClaims :: KM.KeyMap JSON.Value   -- → GUCs, read by RLS policies
  , authRole   :: BS.ByteString          -- → SET LOCAL role
  }
```
— [`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs)

Fifteen lines that carry PostgREST's whole authorization input. Everything else
in this module exists to fill those two fields safely.

**Study this after Phase 6, not before.** Auth runs *first* at runtime, but it
makes far more sense once you already know what the claims are *for*.

---

## The path

```
  Authorization: Bearer …
        │
  Auth.getAuthResult                     (Auth.hs:29 — 34 lines of delegation)
        │
        ├── JwtCache.lookupJwtCache      cached? → decoded claims
        │      └── on miss: Jwt.parseToken → parseAndDecodeClaims → decodeClaims
        │            signature verification against the JWK set
        │            validateClaims / checkForErrors  (exp, nbf, aud, …)
        │
        └── Jwt.parseClaims              (Jwt.hs:112)
               role ← evaluateJSPath(claims, jwt-role-claim-key)
               fallback → the anonymous role
                     │
                  AuthResult
```

Note **what is cached**: `lookupJwtCache` returns decoded *claims*, not an
`AuthResult`. Role resolution runs on every request, after the cache. Work out
why that split is the right one — it is a good question and the answer is about
configuration reload.

---

## Key concepts

**The role is looked up by a path, not a fixed key.** `jwt-role-claim-key` is a
JSPath expression evaluated against the claims
(`evaluateJSPath`, [`JSPath.hs:49`](../../../src/PostgREST/Config/JSPath.hs)),
with its own small parser (`pJSPath`, `:59`). This lets PostgREST consume tokens
from identity providers that nest the role somewhere unpredictable — a
deployment-reality feature rather than an elegance feature.

**Claims validation is separated from decoding.** `decodeClaims` then
`validateClaims`/`checkForErrors` ([`Jwt.hs:46`, `:50`, `:57`](../../../src/PostgREST/Auth/Jwt.hs)).
`checkForErrors` accumulates into a monoid rather than short-circuiting — so
multiple claim problems can be reported at once instead of one at a time.

**`ValidAud = VAString Text | VAArray [Text]`** ([`Jwt.hs:53`](../../../src/PostgREST/Auth/Jwt.hs))
— the `aud` claim is legally either a string or an array of strings, and the type
records that rather than guessing. A small example of a spec detail respected
exactly.

**The cache is invalidated on config change.** `update`
([`JwtCache.hs:75`](../../../src/PostgREST/Auth/JwtCache.hs)) — if the secret
changes and the cache does not clear, tokens signed with a revoked key keep
working. **This is the security-critical invariant of the module.**

**Failure is a first-class taxonomy.** `JwtDecodeError` and `JwtClaimsError`
([`Error/Types.hs:99`, `:109`](../../../src/PostgREST/Error/Types.hs)) are
distinct: malformed-or-unverifiable is a different failure from
verified-but-unacceptable, and clients can tell them apart.

**No token is not an error.** Absent credentials fall back to the anonymous role,
and authorization is then PostgreSQL's problem. This is why PostgREST can serve
public and private data through the same endpoint with no branching.

---

## Traps

- **Assuming the cache stores the role.** It stores claims.
- **Assuming a bad token means 401.** Check which failures produce 401 versus
  403 versus something else — this is exactly where your Phase 7 ledger gets
  filled in.
- **Skipping `JSPath.hs` as configuration plumbing.** It is the mechanism behind
  the module's most-used configuration option.
- **Missing the monoidal error accumulation** in `checkForErrors`. It is a
  deliberate choice with a user-visible effect.
- **Assuming symmetric secrets only.** JWK sets and asymmetric algorithms are
  supported; the key-selection logic is where algorithm-confusion attacks would
  live if they were possible.
- **Studying this before Phase 6.** The claims exist to become GUCs. Without
  that, this module is a JWT library with no visible purpose.

---

## Docs

[`../../docs/auth/`](../../docs/auth/)
