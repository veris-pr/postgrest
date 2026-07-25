# PREREQUISITES — response

The gate before Phase 7 (first half).

## Concept self-test

- [ ] You can explain content negotiation via `Accept`, including `q` weights and
      what a server does with `*/*`. → [`../../READING.md`](../../READING.md)
      *Level 2*
- [ ] You can explain `Range`, `Content-Range`, 206, and 416 without looking them
      up — including the `*` form of `Content-Range`. → *Level 2*
- [ ] You can explain what `Prefer` and `Preference-Applied` promise, and why an
      unapplied preference is omitted rather than rejected. → *Level 2*
- [ ] You can explain when `Location` belongs on a `POST` response. → *Level 2*
- [ ] You can explain what OpenAPI is for and what a generated spec can and
      cannot express. → *Level 2*
- [ ] You can explain `set_config` and `current_setting` as the mechanism a
      function would use to communicate outward. → *Level 1*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phase 2 green.** OpenAPI and media handlers are generated from the schema
      cache; the spec's blind spots are the cache's blind spots.
- [ ] **Phase 3 green.** You catalogued the `Prefer` dimensions; this is where
      they are answered.
- [ ] **Phase 6 green.** `failNotSingular` and the decoders determine what this
      module has to work with.

## Read first

- [ ] [`README.md`](README.md) — especially the note on database-set headers.
- [ ] Your own
      [`../../docs/apirequest/reference/prefer-header.md`](../../docs/apirequest/reference/prefer-header.md)
      — the catalogue you built in Phase 3, now checked against what is echoed.

## Note

This phase is *scored*: 20 predictions, ≥90%. That is deliberate. By Phase 7 you
have studied five modules and the risk is confident fluency without accuracy. A
number is harder to argue with than a feeling, and if the score is low the misses
usually cluster in one place — which tells you exactly what to re-read.
