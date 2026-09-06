# TODO — pipeline

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] Write rejection-stage predictions for the 10 requests in `HOWTO.md §1`.
      *Accept:* each names a stage, a status, and a reason. Committed before any
      reading. **Not delegable.**
- [ ] Run them; record verdicts and, for each `DIVERGENT`, what you believed and
      why. *Accept:* a note per divergence.

## Read

- [ ] Read [`App.hs`](../../../src/PostgREST/App.hs) end to end without opening
      an imported module. *Accept:* a written list of the stages in order, plus
      your unanswered questions logged below.
- [ ] Mark the boundary in `App.hs` between request handling and process
      lifecycle. *Accept:* a line number and a one-sentence justification.
- [ ] For each stage, record its type signature and answer: pure or effectful?
      can it fail? *Accept:* a five-row table. This is the core artifact of the
      phase.
- [ ] `[delegable]` Catalogue every Wai middleware in `App.hs` with its order and
      what it does. *Accept:* scope ledger with `file.hs:line` citations.
- [ ] Identify which middleware run before authentication. *Accept:* a list and
      an explanation of why a CORS preflight needs no token.

## Probe

- [ ] Trace `GET /projects?id=eq.1`; map every response header to the stage that
      set it. *Accept:* a header→stage table.
- [ ] Trace `OPTIONS /projects`; confirm the `NoDb` path and that no query
      reaches the database. *Accept:* an empty SQL trace, and you predicted it.
- [ ] Count the statements emitted for one simple `GET` and explain each.
      *Accept:* a count plus a per-statement note. Expect a surprise.

## Document

- [ ] `docs/pipeline/explanation/the-seven-stages.md` — **diagram mandatory**,
      drawn from memory then corrected. Ends with an "In PostgREST" section.
      *Accept:* every boundary names its type. **Not delegable.**
- [ ] `docs/pipeline/reference/rejection-points.md` — scope ledger: each stage,
      what it can reject, which PGRST code family it produces.
      *Accept:* every stage present, statuses cited to source.
- [ ] `docs/pipeline/reference/middleware.md` — scope ledger of the middleware
      stack in order. *Accept:* `[delegable]` catalogue above, reviewed by you.

## Re-predict

- [ ] Ten new malformed requests; predict rejection stage and status.
      *Accept:* ≥8 correct. Below that, return to the signature table.

## Ledger

- [ ] What does `App.hs` do that your docs do not cover? *Accept:* each item
      becomes a TODO in a later module, or an out-of-scope line with a reason.

## Open questions

*(log questions here as you read; many answer themselves in later phases)*

- [ ] Which stage handles `HEAD`, and is it special-cased or derived from `GET`?
- [ ] Where does the `Server-Timing` header get assembled, and what does
      `withTiming` (`App.hs:272`) actually wrap?
- [ ] What determines whether a request takes the `Db` or `NoDb` branch, and is
      that decision in `App.hs` or in `Plan.hs`?
