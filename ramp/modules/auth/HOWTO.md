# HOWTO — auth

Phase 8. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

**Not delegable**, except `types.py`. Small module, security-critical, and the failure
modes are the content.

---

## 0. Predict

1. A token arrives with `alg: none` and no signature. What should happen, and *where*?
2. A token arrives signed `HS256` but the server is configured for `RS256`. What
   happens if the server trusts the token's `alg`?
3. Is caching a verified token safe? Argue both sides before deciding.
4. No `Authorization` header at all — error, or something else?

Question 2 is the one that matters. If you cannot state the attack, read RFC 7519's
security considerations before writing any code.

## 1. Forge tokens by hand, first

Before reading `Auth/Jwt.hs`. Using PyJWT in a REPL, build:

- a valid token
- an expired one
- one with `nbf` in the future
- one with the wrong audience
- one signed with the wrong key
- one with `alg: none` and no signature
- one signed `HS256` where the server expects `RS256`, using the public key as the HMAC
  secret

*This is the phase's central exercise.* Then send each to the **real binary** and record
the code and message. You now have your expected outputs from an oracle, and you
understand each failure before implementing it.

*Verify:* seven tokens, seven recorded responses from the binary.

## 2. `types.py` — delegable

`AuthResult` and the claim vocabulary. Mirror `Auth/Types.hs`.

## 3. `../runtime/sieve.py`

218 lines upstream. Port the SIEVE policy itself, not an LRU standing in for it — phase
11 compares eviction observations.

*Verify:* unit tests on eviction order against the algorithm's published behaviour, plus
a test that a full cache evicts rather than growing.

## 4. `jwt.py` — the core

Order: decode header → key selection (including `kid` from a JWK set) → **verify with
the algorithm from config** → validate `exp`/`nbf`/`aud` → extract role via JSPath.

*Gotcha — the one that matters:* pass `algorithms=` explicitly to PyJWT, sourced from
configuration. Never from the token. Write the reason as a comment; this is the line a
future reader most needs explained.

*Gotcha:* JSPath for the role claim. `Config/JSPath.hs` is phase 9's module but you need
its parser now — build the minimum here, and note the overlap so phase 9 does not
duplicate it.

*Verify:* all seven forged tokens produce the binary's exact code and message.

## 5. `jwt_cache.py`

Keyed on the raw token bytes, entries expiring with `exp`, evicted by SIEVE.

*Verify:* a second identical request is a cache hit and produces an identical response; an
expired entry is not served; the cache respects its size limit.

*Gotcha:* the cache must not extend a token's life. An entry whose `exp` has passed is
gone, even if it is still in the cache.

## 6. `__init__.py`

`get_auth_result`, including the no-header and no-secret-configured paths.

*Verify:* `probe run corpus/phase-8/`, then **upstream's JWT io tests against the port** —
they are the real acceptance gate here.

## 7. Wire the real claims into phase 6

Phase 6's stub becomes real. Remove the `TODO(phase 8)` constant and confirm the RLS
policy from phase 6 now filters on genuine claims.

*Verify:* the phase-6 RLS corpus cases still pass, now with real tokens rather than a
stub. This is the moment the security model becomes end-to-end.

## 8. Documentation

- `explanation/jwt-to-role.md`
- `explanation/why-caching-verified-tokens-is-safe.md`
- `reference/claims.md` — ledger
- `reference/jwt-config.md`
- `how-to/use-a-nested-role-claim.md`
- `tutorials/forge-a-token-that-fails.md` — written from §1

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 8:

- **upstream's JWT io tests pass against the port**
- every algorithm in the ledger has a status
- expired, wrong-audience, wrong-algorithm, wrong-signature each produce upstream's exact
  code and message
- cache hit and miss are both correct and observable
- **you can name the line that stops an `alg: none` token**

## Gotchas worth a day each

**`algorithms=` from config, never from the token.** If you take one thing from this
module, this is it. It is a two-word mistake with a total-authentication-bypass
consequence, and it has shipped in real libraries and real applications.

**Do not add clock leeway upstream does not have.** PyJWT has a `leeway` parameter and it
is tempting for flaky tests. Check what upstream does; if it has none, neither do you, and
a flaky test means a bad clock in the harness.

**The cache must not extend token life.** An entry past its `exp` is gone. Getting this
wrong turns a cache into an authentication bypass with a time limit.

**Port SIEVE, not LRU.** Substituting a policy changes the eviction observations phase 11
compares — and if you do substitute, record it as a simplification rather than leaving it
implied.
