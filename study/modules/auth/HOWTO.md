# HOWTO — study authentication

Phase 8. Small module, adversarial method: **for each attack, name the line that
stops it, before you run it.**

---

## 1. Predict the rejections

Before reading. For each forged token, predict the PGRST code, the HTTP status,
and — the real prediction — *which function* rejects it:

```
alg: none
HS256 signature, RS256 expected              (algorithm confusion)
valid signature, exp in the past
valid signature, nbf in the future
valid signature, wrong aud
valid signature, aud as an array containing the right value
valid signature, no role claim
valid signature, role claim naming a nonexistent database role
malformed base64
three segments, valid signature, empty claims object
no Authorization header at all
```

**Commit before reading.** Two of these are not errors at all; predicting which
is the interesting part.

---

## 2. Read `Auth/Types.hs` and `Auth.hs` — 49 lines together

The whole surface. `Auth.hs` is pure delegation; reading it first shows you the
shape in two minutes.

**Verify:** you can draw the path from header to `AuthResult` before reading any
implementation.

---

## 3. Read `Auth/Jwt.hs`

`parseToken` → `parseAndDecodeClaims` → `decodeClaims` → `validateClaims` /
`checkForErrors` → `parseClaims`.

**Verify:** for each attack in step 1, you can name the function that rejects it.

**Gotcha:** `checkForErrors` ([`:57`](../../../src/PostgREST/Auth/Jwt.hs))
accumulates rather than short-circuits. Confirm the user-visible effect: send a
token that is both expired *and* has the wrong audience, and see whether you get
one complaint or two.

---

## 4. Read `Config/JSPath.hs` and probe role resolution

The parser (`pJSPath`, `:59`) and the evaluator (`evaluateJSPath`, `:49`).

**Verify:** you can configure `jwt-role-claim-key` to pull a role from a nested
claim — e.g. `.app_metadata.roles[0]` — and make it work.

**Gotcha:** work out what happens when the JSPath matches nothing, and when it
matches a non-string. Both are realistic with third-party identity providers, and
the behaviour is a deliberate choice.

---

## 5. Study the cache invariant

The security-critical part.

1. Authenticate with a valid token; confirm it is cached (check `/metrics` or
   the observation log).
2. Change the JWT secret in the configuration and reload.
3. Send the *same* token again.

**Predict step 3's outcome before running it.** If a token signed with a revoked
secret still worked, that would be a serious flaw — so this is a case where you
are verifying that the obvious bad thing does not happen, and understanding the
mechanism (`update`, [`JwtCache.hs:75`](../../../src/PostgREST/Auth/JwtCache.hs))
that prevents it.

**Verify:** you can state the cache invalidation condition unaided.

---

## 6. Probe asymmetric keys

Configure a JWK set with RS256. Verify a valid token works. Then attempt
algorithm confusion — sign with HS256 using the public key as the shared secret.

**Verify:** you can name the line that makes this impossible.

**Gotcha:** you are studying a defence, not hunting for a bypass. If you believe
you have found a real weakness, **stop** and use the project's security
disclosure process — do not open a public issue, do not publish a proof of
concept, and do not add it to the corpus.

---

## 7. Fill in the Phase 7 ledger

Your `pgrst-codes.md` has `JwtError` rows with rendering but no causes. Complete
them now.

**Verify:** every `JwtDecodeError` and `JwtClaimsError` constructor has a
reproducing token.

---

## 8. Document

- `jwt-to-role.md` — **diagram mandatory**: header to `AuthResult` to GUC.
- `why-the-jwt-cache-is-safe.md` — the invariant and what breaks without it.
- `claims.md` — scope ledger of every claim PostgREST reads or validates.

---

## Done when

- You describe `alg: none` and algorithm confusion, and point at the defending
  line for each.
- You explain what a JSPath role claim buys over a fixed `.role`, with a working
  nested example.
- You state the cache invalidation condition unaided and have demonstrated it.
- Every JWT error constructor has a reproducing token.
- You can explain why a missing token is not an error.

---

## Gotchas

- **A valid token naming a nonexistent role fails later**, in Phase 6's
  `SET LOCAL role`, not here. Predicting *where* is the sharper test.
- **`aud` may legally be an array.** Test both forms.
- **Cache metrics are your visibility** into whether a hit occurred.
- **Clock skew** affects `exp`/`nbf`. Check whether any leeway is configured.
- **Do not commit real secrets** into the corpus — generate test keys in the
  fixture setup.
