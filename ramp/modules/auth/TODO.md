# TODO — auth

Phase 8. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same
commit.

**Not delegable** except `types.py`.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked — including being able to
      state the `alg` confusion attack
- [ ] Phase 7 green: all 42 codes in the ledger, 20-case prediction ≥90%, docs done
- [ ] `probe run --all` green for phases 0–7

## Predict

- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 1–4, committed before reading
      `Auth/Jwt.hs`
      — *accept:* question 2's answer names the attack, not just "it would be bad"

## Forge tokens — before any code

- [ ] Build seven tokens in a REPL: valid, expired, future `nbf`, wrong audience, wrong
      key, `alg: none`, and `HS256`-signed where `RS256` is expected using the public key
      as the secret
- [ ] Send each to the **real binary** and record code and message
      — *accept:* seven recorded oracle responses, which become the corpus expectations
        via `probe record`
- [ ] `tutorials/forge-a-token-that-fails.md` drafted from this

## types.py — delegable

- [ ] `AuthResult` — role, claims, cache-hit state
- [ ] The claim vocabulary
      — *accept:* mirrors [`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs)

## runtime/sieve.py

- [ ] SIEVE eviction policy per
      [`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs)
      — *accept:* the actual policy, not an LRU substitute; if substituted, recorded as a
        simplification in `reference/jwt-config.md` **and** the `In PostgREST` section
- [ ] Eviction-order unit tests
- [ ] Size limit enforced — a full cache evicts rather than growing

## jwt.py — not delegable

- [ ] Decode the header without verifying
- [ ] Key selection, including `kid` against a JWK set with multiple keys
- [ ] **Verify with `algorithms=` from configuration, never from the token**
      — *accept:* a comment explains the attack; a test asserts an `alg: none` token is
        rejected; a test asserts an `HS256` token is rejected when `RS256` is configured
- [ ] HS family (including a base64 binary secret)
- [ ] RS family
- [ ] ES family
      — *accept:* one ledger row per algorithm with a status
- [ ] `exp` validation, with no leeway upstream does not have
      — *accept:* upstream's leeway behaviour checked and matched
- [ ] `nbf` validation
- [ ] `aud` validation, conditional on `jwt-aud` being configured
- [ ] Role extraction via JSPath (`.a.b[0]`)
      — *accept:* minimum JSPath parser built here; the overlap with phase 9's
        `Config/JSPath.hs` is noted in [`../config/TODO.md`](../config/TODO.md) so it is
        not duplicated
- [ ] Each failure produces its distinct `PGRST3xx` code and message
      — *accept:* all seven forged tokens match the binary exactly

## jwt_cache.py

- [ ] Keyed on the **raw token bytes**
- [ ] Entries expire with `exp`
      — *accept:* a test proves an entry past `exp` is not served, even while cached.
        This is an authentication-bypass guard, not an optimisation detail
- [ ] Eviction via SIEVE
- [ ] Hit and miss both produce identical responses
      — *accept:* a repeated request is a hit and is byte-identical after normalization

## __init__.py

- [ ] `get_auth_result`
- [ ] No `Authorization` header → anonymous role, **not** an error
- [ ] No JWT secret configured → everything anonymous
      — *accept:* modelled on
        [`NoJwtSecretSpec.hs`](../../../test/spec/Feature/Auth/NoJwtSecretSpec.hs)
- [ ] `Bearer` case-insensitive; whitespace handled as upstream does

## Wire into phase 6

- [ ] Replace phase 6's claims stub with real claims; remove the `TODO(phase 8)`
- [ ] Phase 6's RLS corpus cases pass with **real tokens**
      — *accept:* this is where the security model becomes end-to-end; assert it
        explicitly

## Verify

- [ ] `probe run corpus/phase-8/` green
- [ ] **Upstream's JWT io tests pass against the port** — the real gate
- [ ] `probe run --all` green for phases 0–7
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/jwt-to-role.md` — every step, every refusal point; `In PostgREST`
- [ ] `explanation/why-caching-verified-tokens-is-safe.md` — the verification-versus-
      authorization distinction, argued
- [ ] `reference/claims.md` — **ledger:** every claim read, every algorithm, port status
- [ ] `reference/jwt-config.md` — secret, JWKS, audience, role claim key, cache size
- [ ] `how-to/use-a-nested-role-claim.md`
- [ ] `tutorials/forge-a-token-that-fails.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
