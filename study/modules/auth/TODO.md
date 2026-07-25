# TODO — auth

Order mirrors [`HOWTO.md`](HOWTO.md).

## Predict

- [ ] Predict code, status, and rejecting function for the 11 tokens in
      `HOWTO.md §1`. *Accept:* committed before reading. **Not delegable.**
- [ ] Identify which of the 11 are not errors at all. *Accept:* predicted, then
      verified.

## Read

- [ ] Read [`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs) and
      [`Auth.hs`](../../../src/PostgREST/Auth.hs) — 49 lines. *Accept:* the path
      from header to `AuthResult` drawn before reading any implementation.
- [ ] Read [`Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs). *Accept:* for
      each attack, the rejecting function named and cited.
- [ ] Read `checkForErrors` (`:57`) closely. *Accept:* you can explain the
      monoidal accumulation and its user-visible effect.
- [ ] Read [`Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs).
      *Accept:* what is cached, keyed how, invalidated when.
- [ ] Read [`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs).
      *Accept:* the grammar `pJSPath` accepts, and `evaluateJSPath`'s behaviour
      on no match and on a non-string match.

## Probe

- [ ] Token corpus in `probe/corpus/phase-8/` covering all 11 cases.
      *Accept:* predictions first; **generated** test keys, no real secrets.
- [ ] Send a token that is both expired and wrong-audience. *Accept:* one
      complaint or two — observed and explained.
- [ ] Configure `jwt-role-claim-key` to pull from a nested claim and make it
      work. *Accept:* a working example, with the config recorded.
- [ ] Probe JSPath no-match and non-string-match. *Accept:* both behaviours
      documented and cited.
- [ ] Test `aud` as a string and as an array. *Accept:* both accepted, per
      `ValidAud`.
- [ ] Send a valid token naming a nonexistent database role. *Accept:* you can
      say which phase rejects it and why it is not this one.

## The cache invariant

- [ ] Authenticate, confirm a cache hit via metrics or observations.
      *Accept:* the hit observed, not assumed.
- [ ] Change the JWT secret, reload, resend the same token. **Predict first.**
      *Accept:* outcome matches the invariant; mechanism cited to
      `JwtCache.update`.
- [ ] State the invalidation condition unaided. *Accept:* written into
      `why-the-jwt-cache-is-safe.md`.

## Asymmetric keys

- [ ] Configure a JWK set with RS256; verify a valid token. *Accept:* working.
- [ ] Attempt algorithm confusion (HS256 signed with the public key).
      *Accept:* rejected, and you can name the defending line.
- [ ] If you believe you have found a real weakness: **stop.** Follow the
      project's security disclosure process. Not a public issue, not a published
      proof of concept, not a corpus entry.

## Complete the Phase 7 ledger

- [ ] Fill in causes for every `JwtDecodeError` and `JwtClaimsError` row in
      `docs/error/reference/pgrst-codes.md`. *Accept:* every constructor has a
      reproducing token.

## Document

- [ ] `docs/auth/explanation/jwt-to-role.md` — **diagram mandatory**, header →
      claims → role → GUC. **Not delegable.**
- [ ] `docs/auth/explanation/why-the-jwt-cache-is-safe.md` — the invariant, the
      mechanism, and what breaks without it. **Not delegable.**
- [ ] `[delegable]` `docs/auth/reference/claims.md` — scope ledger: every claim
      read or validated, with citation.
- [ ] `docs/auth/how-to/use-a-nested-role-claim.md` — from your working example.

## Ledger

- [ ] What does this module do that your docs do not cover?

## Open questions

- [ ] Is there clock-skew leeway on `exp`/`nbf`, and is it configurable?
- [ ] Is the cache keyed on the raw token, and what does that imply for memory
      under many distinct tokens?
- [ ] Why cache claims rather than the whole `AuthResult`?
- [ ] What happens when the JWK set itself is reloaded mid-request?
