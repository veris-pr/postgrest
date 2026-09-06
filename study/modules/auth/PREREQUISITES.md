# PREREQUISITES — auth

The gate before Phase 8.

## Concept self-test

- [ ] You can describe the three parts of a JWT and what is signed.
      → [`../../READING.md`](../../READING.md) *Level 5*
- [ ] You can explain the `alg: none` attack and what defends against it.
      → *Level 5*
- [ ] You can explain algorithm confusion (RS256 → HS256) and why using a public
      key as an HMAC secret is the whole trick. → *Level 5*
- [ ] You can explain `exp`, `nbf`, `iat`, and `aud`, and why `aud` may be either
      a string or an array. → *Level 5*
- [ ] You can explain what a JWK set is and how a key is selected from one.
      → *Level 5*
- [ ] You can explain why validating the signature is not sufficient — what else
      must be checked before a token is trusted. → *Level 5*
- [ ] You can explain how claims reach a row-security policy. → your own
      [`../../docs/maintx/explanation/how-rls-sees-the-jwt.md`](../../docs/maintx/explanation/how-rls-sees-the-jwt.md)
- [ ] You can read a `Monoid` accumulation in Haskell and say how it differs from
      short-circuiting. → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phase 6 green.** Non-negotiable, and the reason this phase comes eighth
      despite running first. The claims exist to become GUCs; without Phase 6
      this module is a JWT library with no visible purpose.
- [ ] **Phase 7 green.** Your `pgrst-codes.md` has `JwtError` rows waiting for
      causes.
- [ ] You can generate test keys (HS and RS) and mint tokens locally.

## Read first

- [ ] [`README.md`](README.md) — especially the note that the cache stores
      claims, not roles.

## A note on method

This phase is adversarial by design: you forge tokens that should fail and name
the line that stops each one. That is *studying a defence*, and it is one of the
better ways to understand security code — you learn the shape of the threat model
from the shape of the code that answers it.

It is not a licence to hunt for bypasses in someone else's project. If you find
something you believe is real, [`HOWTO.md`](HOWTO.md) §6 says what to do, and the
answer is the disclosure process — not a public issue, and not a published proof
of concept.
