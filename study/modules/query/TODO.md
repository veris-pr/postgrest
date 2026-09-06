# TODO — query

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md) — but note this module has the
narrowest delegation boundary in the study.

## Predict

- [ ] Hand-write the SQL you expect for the four requests in `HOWTO.md §1`.
      *Accept:* committed before reading. **Not delegable.**
- [ ] Trace all four; for each divergence record what you believed and why.
      *Accept:* a note per divergence — expect several.

## Read

- [ ] Read [`Statements.hs`](../../../src/PostgREST/Query/Statements.hs) — all
      121 lines. *Accept:* you can sketch the skeleton of `mainRead`,
      `mainWrite`, `mainCall`.
- [ ] Read [`Query.hs`](../../../src/PostgREST/Query.hs). *Accept:* you can say
      what `MainQuery` carries and how `mainQuery` chooses.
- [ ] Follow `readPlanToQuery` for a single node. *Accept:* the fragment call
      sequence, cited.
- [ ] Find the recursion into embedded nodes. *Accept:* you can state exactly
      what one embedded node contributes.
- [ ] Trace where the join condition comes from. *Accept:* connected back to the
      `Relationship` resolved in Phase 4.
- [ ] Read `readPlanToCountQuery`. *Accept:* you can explain how the where-clause
      is shared and why sharing it is required for correctness.
- [ ] Read `mutatePlanToQuery` and `callPlanToQuery`. *Accept:* the shape of each.
- [ ] Read [`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs).
      *Accept:* you can explain when the `pre-request` hook runs and what it can
      change.

## Probe

- [ ] Trace embedding at depths 1, 2, 3; diff between depths. *Accept:* you can
      point at the exact fragment each level adds.
- [ ] Trace a filter on an embedded resource. *Accept:* you can say where the
      filter lands and why.
- [ ] Trace `!inner` versus a plain embed. *Accept:* the SQL difference
      identified and explained.
- [ ] Trace mutations with `return=representation` and `return=minimal`, both
      with `Prefer: tx=rollback`. *Accept:* the `pgrst_source` CTE explained.
- [ ] Trace an RPC call to a scalar function and to a `SETOF` function.
      *Accept:* both shapes explained.
- [ ] Trace `count=exact`, `count=planned`, `count=estimated`. *Accept:* the
      difference in emitted SQL, predicted first.

## Security study

- [ ] Read `escapeIdent` / `pgFmtIdent` and state the escaping rule exactly.
      *Accept:* stated unaided, cited. **Not delegable.**
- [ ] Find **every** call site of `pgFmtLit` and justify each.
      *Accept:* a table of call sites with a justification per row.
      **Not delegable.**
- [ ] Probe hostile identifiers: quotes, backslashes, nulls, unicode tricks,
      very long names. *Accept:* cases in `probe/corpus/phase-5/`, predictions
      first.
- [ ] Confirm in traces that every filter value appears as `$n`, never inline.
      *Accept:* a traced example, and a statement of how you checked
      *every* position rather than the ones you happened to try.
- [ ] If you believe you have found a real vulnerability: **stop**, and follow
      the project's security disclosure process. Do not open a public issue, do
      not publish a proof of concept, do not add it to the corpus.

## Catalogue

- [ ] `[delegable]` `docs/query/reference/operators-to-sql.md` — scope ledger:
      every operator and the SQL fragment it emits, cited. *Accept:* exact
      strings preserved; nothing omitted.
- [ ] `[delegable]` `docs/query/reference/sql-fragments.md` — scope ledger of the
      `pgFmt*` vocabulary: what each produces.

## Document

- [ ] `docs/query/explanation/how-embedding-becomes-sql.md` — **diagram
      mandatory**. The most valuable document in this study. **Not delegable.**
- [ ] `docs/query/explanation/identifiers-vs-values.md` — the escaping/parameter
      boundary with traced examples of both. **Not delegable.**
- [ ] `docs/query/explanation/the-source-cte.md` — `pgrst_source`, mutations, and
      the two `return=` modes. **Not delegable.**
- [ ] `docs/query/how-to/read-generated-sql.md` — normalizing and reading deep
      generated SQL without losing the thread.

## Ledger

- [ ] What does `SqlFragment.hs` contain that your docs do not cover?
      *Accept:* each item a later TODO or an out-of-scope line with a reason.

## Contribution opportunity

- [ ] Any SQL shape that surprised you is undertested by definition. Propose
      cases to [`test/spec/`](../../../test/spec/). *Accept:* a PR, or a note.

## Open questions

- [ ] Is there a nesting depth at which the generated SQL stops being practical,
      and does PostgREST guard against it?
- [ ] How are generated aliases made unique, and can a user-supplied alias
      collide with one?
- [ ] Why is the count query combined rather than issued separately?
- [ ] What exactly can the `pre-request` hook change, and what happens if it
      raises?
