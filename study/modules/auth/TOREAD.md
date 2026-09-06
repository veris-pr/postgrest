# TOREAD — auth

Phase 8's reading slice. Heavy on specifications, light on source — 349 lines of
Haskell implementing several hundred pages of RFC.

---

## Before predicting (stage 1)

**From [`../../READING.md`](../../READING.md):**
- *Level 5 — JWT*: RFC 7519 in full. It is short, and every prediction you are
  about to make is about a claim it defines.
- *Level 5*: OWASP's *JSON Web Token Cheat Sheet* — the attack list is the
  prediction list.

**Your own earlier docs:**
- [`../../docs/maintx/explanation/how-rls-sees-the-jwt.md`](../../docs/maintx/explanation/how-rls-sees-the-jwt.md)
  — what the claims are ultimately for.
- [`../../docs/error/reference/pgrst-codes.md`](../../docs/error/reference/pgrst-codes.md)
  — the `JwtError` rows you are about to complete.

---

## Before `Auth.hs` (stage 2)

**Source:**
- [`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs) — 15 lines.
- [`Auth.hs`](../../../src/PostgREST/Auth.hs) — 34 lines.

---

## Before `Auth/Jwt.hs` (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 5*: RFC 7515 *JSON Web Signature* — the verification procedure, in full.
- *Level 5*: RFC 7518 *JSON Web Algorithms* — as reference, for the algorithm
  identifiers you will see in the key-selection code.

**Source:**
- [`Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs) — all 125 lines.
- [`Error/Types.hs:99–122`](../../../src/PostgREST/Error/Types.hs) —
  `JwtDecodeError` and `JwtClaimsError`, re-read from Phase 7 with causes now in
  view.

---

## Before `JSPath.hs` (stage 4)

**Source:**
- [`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs) — 60 lines,
  parser and evaluator.

**Your own earlier docs:**
- [`../../docs/apirequest/reference/query-grammar.md`](../../docs/apirequest/reference/query-grammar.md)
  — you have written one grammar already; `pJSPath` is a much smaller instance of
  the same shape and should read easily now.

**External:**
- postgrest.org — the `jwt-role-claim-key` documentation, and any identity
  provider's token format you have handy (the nesting in real provider tokens is
  the motivation for the whole feature).

---

## Before the cache work (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 5*: OWASP's material on token revocation and session invalidation — the
  framing for why the invariant matters.

**Source:**
- [`Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs) — all 115 lines,
  especially `update` (`:75`).
- [`AppState.hs`](../../../src/PostgREST/AppState.hs) — only the JWT-cache
  wiring. You study `AppState` properly in Phase 10.

---

## Before the asymmetric work (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 5*: RFC 7517 *JSON Web Key* — the set format and key selection.

**From this repository:**
- [`test/io/secrets/`](../../../test/io/secrets/) — upstream's test keys and how
  they are configured. Use this pattern rather than inventing your own, and never
  commit a real secret.
- [`test/io/test_auth.py`](../../../test/io/test_auth.py) — upstream's auth
  assertions. The most directly useful test file in the repository for this
  phase.

---

## Deliberately not yet

- `Config.hs` in full — Phase 9. You need only the JWT-related options now.
- `AppState.hs` in full — Phase 10.

---

## Docs you will write

In [`../../docs/auth/`](../../docs/auth/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `jwt-to-role.md` | explanation | **Diagram mandatory.** The full path, header to GUC — completes the bridge Phase 6 started |
| `why-the-jwt-cache-is-safe.md` | explanation | The invariant and the mechanism. The security argument of the module |
| `claims.md` | reference | Scope ledger: every claim read or validated |
| `use-a-nested-role-claim.md` | how-to | From your working example; a common real-world need |

**`jwt-to-role.md` plus Phase 6's `how-rls-sees-the-jwt.md` together are the
complete authorization story** — from `Authorization:` header to a policy
decision inside PostgreSQL. That pair is the most valuable thing this study
produces after the SQL-generation docs.
