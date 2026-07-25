# PREREQUISITES — auth (phase 8)

Unaided, before phase 8 opens. Small module, security-critical: the gate is entirely
about understanding, since the code is short.

---

## Working prerequisites

- [ ] **Phase 7 green.** All 42 PGRST codes in the ledger with statuses; the
      twenty-case prediction scored ≥90%; both modules' docs written.
- [ ] Phase 7's `PGRST3xx` rows are in the ledger as `planned (phase 8)` — this phase
      fills them in.
- [ ] Phase 6's claims stub is clearly marked `TODO(phase 8)` and has not been mistaken
      for working auth.
- [ ] `probe run --all` green for phases 0–7.

## JWT — the real gate

- [ ] You have read **RFC 7519 completely**, including the security considerations.
      → [level 7](../../READING.md#level-7--tokens-and-verification)
- [ ] You can describe a JWT's three parts and what is and is not encrypted. → level 7
- [ ] **You can state the `alg` confusion attack** — both the `alg: none` variant and
      the RS-to-HS variant where the public key becomes the HMAC secret — and say why
      the server must take the algorithm from configuration. → level 7
- [ ] You can explain `exp`, `nbf`, `iat`, and `aud`, and which are validated when.
      → level 7
- [ ] You can explain what a JWK set is and what `kid` selects. → level 7, RFC 7517
- [ ] You can explain the difference between symmetric (HS) and asymmetric (RS, ES)
      signing, and what each requires the server to hold. → level 7, RFC 7515

## Caching and security

- [ ] **You can explain why caching a *verified token* is safe while caching an
      *authorization decision* would not be.** Argue it before reading upstream's
      position — this is the module's second explanation doc.
- [ ] You can explain what must be true of a cache key for a cached verification to be
      sound.
- [ ] You can explain why a cache entry must not outlive its token's `exp`, and what the
      consequence of getting that wrong is.
- [ ] You can explain what a cache eviction policy is, and roughly what distinguishes
      SIEVE from LRU. → `Cache/Sieve.hs` and the SIEVE algorithm

## Python

- [ ] You can use PyJWT to encode and decode a token, and you know that `algorithms=` is
      a required argument on decode and **why**. → level 0, PyJWT docs
- [ ] You can generate an RSA keypair and sign a token with it. → PyJWT + `cryptography`

## Reading Haskell

- [ ] You can read `jose-jwt` usage well enough to see which algorithms are permitted and
      where that list comes from.
      → [level 1](../../READING.md#level-1--reading-haskell) + `jose-jwt` docs
- [ ] You can read `Cache/Sieve.hs`'s mutable-state code — it uses STM — well enough to
      extract the *policy* from the concurrency.
      → level 1, [level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you)

## Concepts specific to this module

- [ ] You can explain why a missing `Authorization` header is not an error in PostgREST.
- [ ] You can explain why the role claim needs a configurable path rather than a fixed
      key — what does that make possible?
- [ ] You can explain what "no JWT secret configured" means operationally.

## Scaffold docs you must have read

- [ ] `docs/maintx/explanation/how-rls-sees-the-request.md` — **required.** This module
      supplies the claims that diagram depends on, and phase 8 completes the chain it
      describes.
- [ ] `docs/error/reference/pgrst-codes.md` — the `PGRST3xx` rows you are about to fill.
- [ ] `docs/pipeline/explanation/seven-stages.md` — this module is stage 1, the first
      thing that touches a request.

---

## If any box in the JWT section is unchecked

Close it before writing code. This is a ~300-line module where the entire difficulty is
conceptual: the implementation is a few PyJWT calls, and the difference between a correct
one and a total authentication bypass is understanding the `alg` attack. That
understanding is not something to acquire while debugging.
