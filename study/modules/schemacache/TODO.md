# TODO — schemacache

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] List what PostgREST must know to answer the five requests in
      `HOWTO.md §1`, then list the cache fields you expect. *Accept:* committed
      before reading `SchemaCache.hs`. **Not delegable.**
- [ ] Compare with [`SchemaCache.hs:81`](../../../src/PostgREST/SchemaCache.hs).
      *Accept:* a note per field you missed, and why you missed it.

## Read

- [ ] Read [`Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs)
      end to end. *Accept:* you can distinguish O2M from M2O from one FK, and say
      why `O2O` needs `isParent`.
- [ ] Read [`Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs).
      *Accept:* you can explain what `FuncVolatility` changes about a call.
- [ ] Read `Identifiers.hs`, `Table.hs`, `Representations.hs`. *Accept:* you can
      say why `ColumnMap` is insertion-ordered and what would break otherwise.
- [ ] Work through `SchemaCache.hs` a query at a time, not top to bottom.
      *Accept:* every catalog query extracted (below).

## Experiment — the core of this phase

- [ ] `[delegable]` Extract every catalog query from `SchemaCache.hs` into
      runnable `.sql` files under `probe/sql/`. *Accept:* each file names its
      source `SchemaCache.hs:line`; each runs unmodified in `psql`.
- [ ] Run each against the fixture DB; annotate the output. *Accept:* for the
      relationships query, you can trace one output row to the FK that produced
      it. **Not delegable.**
- [ ] Run the long queries CTE by CTE. *Accept:* notes on what each CTE
      contributes.
- [ ] Predict, then measure, the `dump-schema` diff for: a new FK; a new view
      over an existing table; a new junction table. *Accept:* three predictions,
      three diffs, notes on every miss.
- [ ] Build a view that supports embedding, then one that breaks inference.
      Predict which breaks before testing. *Accept:* both cases in
      `probe/corpus/phase-2/`, with your reasoning.

## Catalogue

- [ ] `[delegable]` `docs/schemacache/reference/relationship-kinds.md` — scope
      ledger: every cardinality, its detection rule, its citation.
      *Accept:* `ComputedRelationship` included; no kind missing.
- [ ] `[delegable]` `docs/schemacache/reference/cache-fields.md` — scope ledger of
      all seven `SchemaCache` fields with what each enables.
- [ ] `[delegable]` Catalogue the version-gated catalog queries. *Accept:* each
      with the version condition and its citation.

## Document

- [ ] `docs/schemacache/explanation/catalog-to-cache.md` — **diagram mandatory**,
      drawn from memory then corrected. Ends with "In PostgREST".
      **Not delegable.**
- [ ] `docs/schemacache/explanation/relationships-through-views.md` — the
      inference mechanism, including a case that breaks it. **Not delegable.**
- [ ] `docs/schemacache/how-to/run-the-catalog-queries-yourself.md` — the
      extraction procedure, repeatable when upstream changes.

## Ledger

- [ ] What does `SchemaCache.hs` do that your docs do not cover? *Accept:* each
      item becomes a later TODO or an out-of-scope line with a reason.

## Contribution opportunity

- [ ] Relationship-inference-through-views is behind a recurring class of
      upstream issues. If your experiments produce a clearer minimal example than
      the existing documentation, that is a documentation PR. *Accept:* an issue
      or PR opened, or a written note on why not.

## Open questions

- [ ] Why does PostgREST cache timezone names? What request needs them?
- [ ] How does the cache handle a table the authenticated role cannot see — is it
      absent, or present and filtered later?
- [ ] What happens to in-flight requests during a cache swap?
- [ ] Why is the fuzzy index part of the cache rather than computed on demand?
