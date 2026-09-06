# PREREQUISITES — error

The gate before Phase 7 (second half).

## Concept self-test

- [ ] You can name the three rejection points and what each can reject.
      → your own
      [`../../docs/pipeline/reference/rejection-points.md`](../../docs/pipeline/reference/rejection-points.md)
- [ ] You can explain the difference between a parse failure and a resolution
      failure, and give an example of each. → your own
      [`../../docs/apirequest/explanation/parse-versus-resolve.md`](../../docs/apirequest/explanation/parse-versus-resolve.md)
- [ ] You can explain what information a raw database error can leak about a
      schema, and why that matters for an anonymous caller.
      → [`../../READING.md`](../../READING.md) *Level 4*
- [ ] You can explain `RAISE` in PL/pgSQL, including `USING DETAIL` and `HINT`.
      → *Level 1*
- [ ] You can explain what makes an error message useful — the difference between
      naming a failure and enabling a fix. → *Level 2*
- [ ] You can read a large sum type and enumerate its constructors exhaustively
      without missing one. → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phases 1, 3, 4, 6 green.** Every family in this module is produced by one
      of those phases. You are cataloguing failures you have already caused —
      which is why this half comes at the end.
- [ ] **Phase 7 first half** ([`../response/`](../response/)) complete, so the
      status/header machinery is already understood and only the body shape is
      new.

## Read first

- [ ] [`README.md`](README.md) — especially the taxonomy table and the note on
      the anonymous/authenticated split.

## Note on delegation

This module has the most delegable work in the study: the PGRST code ledger is
mechanical extraction and benefits from patience more than insight. But the
*reproductions* are not delegable — finding a request that provokes each error is
where you discover that some are unreachable, some need bizarre setup, and some
are documented but do not exist. That discovery is the point of building the
ledger yourself rather than reading upstream's.
