# TODO — error

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md) — this module has the most delegable
work in the study, and the least judgment in that work.

## Predict

- [ ] Predict code, status, and which of `message`/`details`/`hint` are populated
      for the 10 failures in `HOWTO.md §1`. *Accept:* committed before reading.
      **Not delegable.**
- [ ] Predict which offer remediation and what it should say. *Accept:* a
      per-error note; compare afterwards.

## Read

- [ ] Read [`Error/Types.hs`](../../../src/PostgREST/Error/Types.hs) completely
      and list every constructor of every family. *Accept:* a written checklist
      produced *before* any rendering code is read.
- [ ] Walk [`Error.hs`](../../../src/PostgREST/Error.hs) constructor by
      constructor. *Accept:* each checklist entry has a status, code, message
      template, and populated fields.
- [ ] Confirm the PGRST prefix-to-family mapping from source. *Accept:* stated
      and cited — not assumed from the README.
- [ ] Read the `PgError` `Authenticated` handling. *Accept:* what is withheld,
      and where the branch is.

## Catalogue

- [ ] `[delegable]` `docs/error/reference/pgrst-codes.md` — the full scope
      ledger: code, status, constructor, exact message template, populated
      fields, citation. *Accept:* every constructor from the checklist appears;
      exact strings preserved byte for byte; no silent omissions.
- [ ] `[delegable]` `docs/error/reference/error-families.md` — scope ledger of
      the families and their prefix ranges.

## Reproduce

- [ ] Find a reproducing request for every ledger entry; add to
      `probe/corpus/phase-7/`. *Accept:* entries with no reproduction are marked
      `no reproduction found`, never dropped. **Not delegable** — this is where
      the ledger earns its value.
- [ ] Record the setup needed for the awkward ones. *Accept:* setup captured with
      the case, so it is repeatable.

## Experiment

- [ ] Cause the same PostgreSQL error anonymously and authenticated; diff.
      *Accept:* the withheld information identified.
- [ ] Write a PL/pgSQL function raising a structured error with a JSON detail
      payload. *Accept:* the API error observed and explained.
- [ ] Combine it with a GUC-set status. *Accept:* an application-defined error
      contract, entirely in SQL, demonstrated end to end.

## Document

- [ ] `docs/error/explanation/errors-carry-remediation.md` — the design argument,
      with the fuzzy index as evidence and examples from your ledger.
      **Not delegable.**
- [ ] `docs/error/explanation/error-body-shape.md` — the four fields, when each
      is populated, and what clients may rely on. **Not delegable.**
- [ ] `docs/error/how-to/raise-a-structured-error-from-sql.md` — from your
      experiment.

## Ledger

- [ ] What does `Error.hs` do that your docs do not cover?

## Contribution opportunity

- [ ] A complete, reproducible PGRST code reference is frequently requested and
      hard to maintain. If yours is more complete than what postgrest.org offers,
      that is a strong documentation contribution. *Accept:* an issue or PR
      opened, or a written note on why not.

## Open questions

- [ ] Are any constructors unreachable in current code?
- [ ] Which errors are produced *outside* this module, by the HTTP layer?
- [ ] Is the code-to-status mapping ever ambiguous — one code, two statuses?
- [ ] When `details` is structured JSON rather than text, what decides?
