# HOWTO — schemacache

Phase 2. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Partly delegable: individual decoders, once the loader's shape exists and you have
written the first two by hand. The relationship-inference logic is not.

---

## 0. Predict

Write down, before reading:

1. Does PostgREST read `information_schema` or `pg_catalog`? Why would a project
   choose the harder one?
2. How would you decide, from the catalog alone, whether an embed between two
   tables is one-to-many or many-to-one?
3. What makes a table a "join table" for many-to-many purposes?
4. Is a view insertable?

## 1. Build the test schema first

Before reading any Haskell. In `psql`, create a schema containing every case you
will need to distinguish:

- two tables with a plain FK (one-to-many)
- **two FKs from one table to the same target** — the ambiguity case phase 4 needs
- a join table whose PK is exactly two FKs (many-to-many)
- a one-to-one via a unique FK
- a view over a table, and a view with an `INSTEAD OF` trigger
- a function with `IN`/`OUT` params, one `STABLE`, one `VOLATILE`, one returning
  `SETOF`
- a composite-typed column and an array-typed column

*Why first:* every step below is checked against this schema, and building it now
forces you to state what distinctions the module must make.

*Verify:* you can name, for each object, which part of the cache it should end up
in.

## 2. Extract and run every catalog query by hand

Read [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) looking **only** for
SQL. Copy each query into `psql`, run it against your schema, and read the rows.

*This is the most valuable step in the phase.* The Haskell is decoding; the SQL is
the knowledge.

*Verify:* `how-to/run-the-catalog-queries-by-hand.md` is written from this step,
and every query has a row in `reference/catalog-queries.md` with what it returns.

*Gotcha:* some queries are parameterised by schema list and PG version. Note which,
because the port must parameterise them the same way.

## 3. `identifiers.py`

Tiny and first because everything names it. `QualifiedIdentifier(schema, name)`,
frozen, hashable — it is used as a dict key throughout.

*Verify:* `pytest tests/schemacache/test_identifiers.py`. Equality and hashing
behave; a schema-qualified name round-trips.

## 4. `tables.py`

Tables and columns from the catalog rows, in `attnum` order.

*Verify:* every table in your test schema appears, with columns in the same order
`psql`'s `\d` shows, and nullability and defaults correct.

*Gotcha:* insertable/updatable for views. Read upstream's computation rather than
guessing; both plausible guesses are wrong for some case.

## 5. `relationships.py` — the interesting part

FK rows become relationships with cardinality. Write the inference as an explicit
decision, not a chain of conditionals you cannot explain.

*Verify:* one test per cardinality against your test schema — O2M, M2O, O2O, M2M —
and one asserting that two FKs to the same table produce **two distinguishable**
relationships.

*Gotcha:* relationships are directional and both directions exist. `projects` →
`tasks` and `tasks` → `projects` are different entries with different cardinality.

*Not delegable.* This is the logic phase 4's disambiguation errors come from.

## 6. `routines.py`

Params, volatility, return type, media handlers.

*Verify:* the `STABLE`, `VOLATILE`, and `SETOF` functions from your schema each
decode correctly; volatility is recorded, because phase 6 branches on it.

## 7. `representations.py`

Casts between Postgres types and media types. Smaller than it sounds; read
[`Representations.hs`](../../../src/PostgREST/SchemaCache/Representations.hs) and
port the lookup.

## 8. `__init__.py` — the loader

Run the queries, decode, assemble, and hold the result. Plus `dbTimezones`, which
phase 3 needs and which is easy to forget.

*Verify:* the server loads the cache at startup before opening the main socket —
upstream does this explicitly ([`App.hs:103`](../../../src/PostgREST/App.hs)), and
the ordering matters for readiness in phase 10.

## 9. `--dump-schema` and the parity gate

Implement enough of the flag to dump the cache, then compare against the binary's
output for **upstream's own fixture database**
([`test/spec/fixtures/`](../../../test/spec/fixtures/)).

*Verify:* `probe run corpus/phase-2/` green after normalization. Differences in key
order are normalization; differences in content are real.

*Gotcha:* the dump formats will not match byte for byte, and forcing them to is not
the goal. Normalize to a canonical structure and compare that — then say so in
`reference/cache-contents.md`.

## 10. Documentation

- `explanation/what-the-server-must-know.md`
- `explanation/relationship-inference.md` — **diagram the cardinality decision**
- `reference/catalog-queries.md` — ledger, every query, port status
- `reference/cache-contents.md`
- `how-to/run-the-catalog-queries-by-hand.md`
- `tutorials/read-your-own-schema.md` — last, from a clean checkout

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 2:

- `--dump-schema` matches the binary for upstream's fixture database, normalized
- every catalog query has a ledger row with a status
- cardinality correct for O2M, M2O, O2O, M2M, and two-FKs-to-one-table
- you can run the catalog queries in `psql` and read the results unaided
- docs off `planned`

## Gotchas worth a day each

**Do not use `information_schema` because it is easier.** It is easier and it is
wrong for this project: slower, and it omits things upstream needs. If you take the
shortcut, `reference/catalog-queries.md` must say so loudly, because every later
phase inherits the gap.

**PG version differences are real.** Catalog shapes change between major versions,
and upstream branches on `PgVersion` in places. Note where; the port needs the same
branches or an explicit minimum version.

**The cache is big and comparing it is fiddly.** Build the canonical-form
normalization once, properly, in phase 0's `normalize.py` style — pure and tested —
rather than ad-hoc comparison code you will rewrite three times.

**Column order is not incidental.** CSV output order and OpenAPI property order
both depend on it, and both are compared in phase 7. A dict that lost `attnum`
ordering here surfaces as a mysterious phase-7 divergence.
