# TODO — error

Phase 7, **built before** [`response`](../response/TODO.md).

Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same commit.

Delegable: `types.py`. **Not** the SQLSTATE mapping or message text.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 6 green
- [ ] `probe run --all` green for phases 0–6

## Predict

- [ ] Guess the number of PGRST codes, committed before looking
      — *accept:* compared against the real count; the gap is noted in
        `explanation/errors-carry-remediation.md`
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–4

## Enumerate — before any implementation

- [ ] Extract every PGRST code from
      [`Error.hs`](../../../src/PostgREST/Error.hs) mechanically
      — *accept:* the count matches the 42 in [`README.md`](README.md); if it does not,
        upstream has moved and [`README.md`](README.md) is updated
- [ ] Every code has a row in `reference/pgrst-codes.md` with status, message, and
      family, before implementation starts
      — *accept:* the ledger is exhaustive first; implementation fills in statuses

## types.py — delegable

- [ ] Base error type carrying code, message, details, hint
- [ ] `ApiRequestError` family (`PGRST1xx`)
- [ ] `SchemaCacheError` family (`PGRST2xx`)
- [ ] `JwtError` family (`PGRST3xx`)
- [ ] Connection and cache errors (`PGRST0xx`)
- [ ] `PgError` carrying the authenticated flag
      — *accept:* mirrors `Error/Types.hs` class for class; **not** collapsed into one
        exception with a code field; each family a distinct subclass under mypy

## SQLSTATE mapping — not delegable

- [ ] The mapping table, in code and in `reference/pg-error-mapping.md` together
- [ ] Unique violation → 409
- [ ] Foreign key violation
- [ ] Check violation
- [ ] Undefined table / undefined column
- [ ] Insufficient privilege → **401 or 403 depending on whether a JWT was supplied**
      — *accept:* both branches tested; the distinction is upstream's and must not be
        flattened
- [ ] Raised exceptions from SQL (`RAISE` with a custom SQLSTATE)
      — *accept:* code, message, details, and hint all propagate

## __init__.py

- [ ] Error → status
- [ ] Error → the four-field body
      — *accept:* `details` and `hint` are `null` versus absent exactly as upstream has
        them
- [ ] Headers where applicable — the 300 candidate hint, `WWW-Authenticate`
- [ ] The 300 hint lists candidates in upstream's order
      — *accept:* order originates in the schema cache; a divergence is a phase-2 bug
- [ ] `configClientErrorVerbosity` switch present, wired in phase 9
      — *accept:* the switch exists with a `TODO(phase 9)` on its source
- [ ] `PGRST002` for an absent cache, distinct from unknown-table errors
      — *accept:* tested; different family

## Fuzzy suggestion

- [ ] "Did you mean" table suggestions, or a recorded simplification
      — *accept:* if not matching upstream's `fuzzyset` output, the difference is
        recorded in `reference/pgrst-codes.md` **and** in the `In PostgREST` section.
        Unrecorded is not acceptable

## Verify

- [ ] One real request per reachable family, against both servers
      — *accept:* `PGRST3xx` recorded as `planned (phase 8)` rather than omitted
- [ ] Message text matches for every implemented code
      — *accept:* upstream's io error tests pass for those codes
- [ ] `probe run corpus/phase-7/` green for implemented codes
- [ ] `probe run --all` green for phases 0–6
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/errors-carry-remediation.md` — why `hint` is a commitment; with
      `In PostgREST`
- [ ] `explanation/error-body-shape.md` — why four fields, stable across families
- [ ] `reference/pgrst-codes.md` — **ledger, all 42**, no silent gaps
- [ ] `reference/pg-error-mapping.md` — the SQLSTATE table
- [ ] `how-to/raise-a-structured-error-from-sql.md`
- [ ] `tutorials/trigger-one-error-per-family.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)

## Contribution track

- [ ] While reading every error path, note every hint that would not actually help a
      user
      — *accept:* a list; these are candidate upstream improvements, hand-written per
        [`../../PLAN.md`](../../PLAN.md) §8
