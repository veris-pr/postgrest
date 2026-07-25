# TOREAD — auth (phase 8)

This phase's reading is most of its work. ~300 lines of code, and the difference between
correct and catastrophic is entirely in the specifications.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing — but the gate already required RFC 7519. If you skipped it, go back; the
predictions are worthless without it and the code is dangerous without it.

## Before forging tokens

**Curriculum:** [level 7](../../READING.md#level-7--tokens-and-verification)

| Read | For |
|---|---|
| RFC 7519 — **JWT**, complete, including §11 security considerations | the specification. The gate required this; re-read §11 |
| RFC 7515 — **JWS** | signatures, and the `alg` header's role — which is *not* to select the verification algorithm |
| RFC 7517 — **JWK** | key sets, `kid` selection |
| PyJWT docs — `decode`, `algorithms=`, `options`, `leeway` | the port's mechanism. Note that `algorithms=` is required, and why |
| `cryptography` docs — key generation | for forging asymmetric-signed tokens |

**Project docs, read critically:**

- [`docs/references/auth.rst`](../../../docs/references/auth.rst) — upstream's auth
  reference. Check against `Auth/Jwt.hs`.
- [`docs/explanations/external_auth.rst`](../../../docs/explanations/external_auth.rst) —
  why the role claim path is configurable: third-party identity providers whose token
  shapes PostgREST does not control.
- [`docs/explanations/db_authz.rst`](../../../docs/explanations/db_authz.rst) — re-read
  from phase 6, now from the token end rather than the policy end.

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs) | small | `AuthResult` and the claim vocabulary |
| 2 | [`Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs) | 125 | **the core.** Where the algorithm list comes from — trace it to config, and confirm it is never read from the token |
| 3 | [`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs) | small | how the role claim is addressed. Phase 9's file, needed now |
| 4 | [`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) | 218 | the eviction **policy**; read past the STM to the algorithm |
| 5 | [`Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs) | 115 | what is keyed, and how expiry interacts with eviction |
| 6 | [`Auth.hs`](../../../src/PostgREST/Auth.hs) | small | assembly, and the no-header and no-secret paths |
| 7 | [`App.hs:160–163`](../../../src/PostgREST/App.hs) | 4 | how the result is consumed, and the role captured before the error path |

Step 2 has one specific task: **find where the permitted algorithm list comes from and
prove to yourself it is configuration.** That single fact is the module.

## Before the SIEVE port

**Support:** the SIEVE eviction algorithm as published — upstream names it in
`Cache/Sieve.hs`'s module header, so start from the paper or description it refers to
rather than inferring the policy from the Haskell. Then read the Haskell to confirm.

**Curriculum:** [level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you)
— Marlow on STM, the relevant sections only. You need enough to separate the policy from
the concurrency machinery, and the port's single-event-loop analog means most of that
machinery does not carry over.

## Upstream tests, as specification

[`test/spec/Feature/Auth/`](../../../test/spec/Feature/Auth/) is seven files and it is
this phase's specification:

| File | Covers |
|---|---|
| [`AuthSpec.hs`](../../../test/spec/Feature/Auth/AuthSpec.hs) | the main behaviour |
| [`AsymmetricJwtSpec.hs`](../../../test/spec/Feature/Auth/AsymmetricJwtSpec.hs) | RS/ES, JWK sets, `kid` |
| [`AudienceJwtSecretSpec.hs`](../../../test/spec/Feature/Auth/AudienceJwtSecretSpec.hs) | `aud` validation |
| [`BinaryJwtSecretSpec.hs`](../../../test/spec/Feature/Auth/BinaryJwtSecretSpec.hs) | base64 binary secrets |
| [`JwtCacheSpec.hs`](../../../test/spec/Feature/Auth/JwtCacheSpec.hs) | the cache |
| [`NoAnonSpec.hs`](../../../test/spec/Feature/Auth/NoAnonSpec.hs) | no anonymous role configured |
| [`NoJwtSecretSpec.hs`](../../../test/spec/Feature/Auth/NoJwtSecretSpec.hs) | no secret configured |

Plus [`test/io/test_auth.py`](../../../test/io/test_auth.py) — **this one runs against
your port unchanged** and is the phase's acceptance gate. Read it early so you know what
you are being held to.

And [`test/observability/Observation/JwtCache.hs`](../../../test/observability/Observation/JwtCache.hs)
— skim; the cache observations are phase 11.

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Alongside — needed at phase 9

[level 5 revisited + the config material](../../READING.md) — upstream's
[`docs/references/configuration.rst`](../../../docs/references/configuration.rst) and
[`test/io/configs/`](../../../test/io/configs/). Phase 9's options ledger is large and
exhaustive, and skimming the config reference now makes it much less daunting.

---

## Prerequisite scaffold docs

- [`docs/maintx/explanation/how-rls-sees-the-request.md`](../../docs/maintx/README.md) —
  **required.** This module supplies the claims; phase 8 completes the chain that diagram
  describes.
- [`docs/error/reference/pgrst-codes.md`](../../docs/error/README.md) — the `PGRST3xx`
  rows you now fill in.
- [`docs/pipeline/explanation/seven-stages.md`](../../docs/pipeline/README.md) — this is
  stage 1.

---

## Docs you will write

Phase 8 is open until all six are off `planned` in
[`../../docs/auth/README.md`](../../docs/auth/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `jwt-to-role.md` | explanation | Every step from header to role, and **every point that can refuse**. `In PostgREST`. |
| `why-caching-verified-tokens-is-safe.md` | explanation | The verification-versus-authorization distinction, argued properly. The `exp` bound is the crux. |
| `claims.md` | reference | **Scope ledger:** every claim read, every algorithm supported, port status. |
| `jwt-config.md` | reference | Secret, JWKS, audience, role claim key, cache size — and any SIEVE simplification. |
| `use-a-nested-role-claim.md` | how-to | Configure a role claim inside a nested object. |
| `forge-a-token-that-fails.md` | tutorial | **Last**, written from the §1 exercise. Ends by naming the line that stops an `alg: none` token. |

`jwt-to-role.md` should be written so that a reader can audit the implementation against
it. It is the doc that makes the security of this module checkable by someone other than
you.
