# PREREQUISITES — schemacache

The gate before Phase 2. This is the most demanding gate in the study, because
this is the phase whose gaps propagate furthest.

## Concept self-test

- [ ] You can query `pg_catalog` directly — `pg_class`, `pg_attribute`,
      `pg_constraint`, `pg_namespace` — without a reference open.
      → [`../../READING.md`](../../READING.md) *Level 1*
- [ ] You can write SQL that lists every foreign key between two schemas.
      → *Level 1*
- [ ] You can explain what a foreign key constraint records in the catalog, and
      how a composite key is stored. → *Level 1*
- [ ] You can explain how a view's columns relate to their source table columns,
      and what makes that relationship traceable or not. → *Level 1*
- [ ] You can explain function volatility (`IMMUTABLE`/`STABLE`/`VOLATILE`) and
      what it permits the planner to do. → *Level 1*
- [ ] You can read a CTE-heavy query by materializing one CTE at a time.
      → *Level 1*
- [ ] You can read a Haskell record type with seven fields and say what each
      field's type implies about its use. → *Level 0*
- [ ] You can read a `HashMap k v` type and say what the key identifies.
      → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green.** `probe` works; you can dump and diff schema output.
- [ ] **Phase 1 green.** You know where the schema cache sits in the pipeline and
      that `actionPlan` takes it as an argument.
- [ ] `psql` access to the fixture database, with fixtures loaded via `io-init`.
- [ ] You can build and run the binary well enough to use `--dump-schema`.

## Read first

- [ ] [`README.md`](README.md) — especially the seven-field record and the
      cardinality table.
- [ ] Your own [`../../docs/pipeline/explanation/the-seven-stages.md`](../../docs/pipeline/explanation/the-seven-stages.md).

## A warning specific to this module

This gate is stricter than the others on purpose. The phase looks like plumbing —
catalog queries, hash maps, no interesting algorithms — and the natural move is
to skim it and get to the parser. Phases 4 and 5 are built entirely on this one.
Every hour saved here is repaid with interest, in confusion, later.

If your PostgreSQL boxes above are red, do *Level 1* properly before starting.
That is the intended use of this page.
