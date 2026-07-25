# PREREQUISITES — schemacache (phase 2)

Unaided, before phase 2 opens. Each box points at the
[`../../READING.md`](../../READING.md) level that teaches it.

---

## Working prerequisites

- [ ] **Phase 1 green.** Server boots on TCP and a unix socket, CORS matches,
      `probe run corpus/phase-1/` is all `NOT-IMPLEMENTED` with no `ERROR`, and both
      pipeline explanation docs are written.
- [ ] Phase 0 still green (`probe run --all`).
- [ ] You have a Postgres instance you can create and drop schemas in freely.

## Postgres — the real gate for this phase

- [ ] You can write a query joining `pg_class`, `pg_namespace`, and `pg_attribute`
      to list a table's columns with types and nullability — **from memory of the
      structure**, looking up only exact column names.
      → [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
- [ ] You can explain what `oid`, `relkind`, `attnum`, and `attnotnull` are. → level 2
- [ ] You can explain the difference between `pg_catalog` and `information_schema`,
      and name one thing the latter hides. → level 2
- [ ] You can read `pg_constraint` and identify a foreign key, including which
      columns on which side. → level 2
- [ ] You can explain function volatility — `IMMUTABLE`, `STABLE`, `VOLATILE` — and
      what it permits in a read-only transaction. → level 2
- [ ] You can say when a view is updatable in Postgres without a trigger. → level 2
- [ ] You have read Rogov chapters 1–3, or can explain relations, tuples, and how a
      table is physically organised. → level 2

## Relational modelling

- [ ] You can explain, from foreign keys and uniqueness alone, how to distinguish
      one-to-many from many-to-one from one-to-one. **Before** reading upstream's
      answer — this is the phase's central logic and predicting it is the point.
- [ ] You can explain what makes a table a join table, and why many-to-many needs
      one.
- [ ] You can name a case where two tables have more than one valid relationship
      between them, and say why that is a problem for an API that embeds by name.

## Reading Haskell

- [ ] Phase 1's Haskell floor still holds, and reading
      [`App.hs`](../../../src/PostgREST/App.hs) felt tractable by the end.
      → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read a record type with many fields and a `deriving` clause. → level 1
- [ ] You can read a multi-line quasi-quoted SQL string in Haskell and extract just
      the SQL. → level 1 — this is most of what phase 2 asks of you

## Concepts specific to this module

- [ ] You can explain why a server would cache the catalog rather than query it per
      request, and what that trades away.
- [ ] You can explain what goes wrong when the cache is stale — and why upstream
      offers `SIGUSR1` and `NOTIFY` reloads at all.
- [ ] You can explain why "the database is the API definition" makes this module
      load-bearing rather than an optimisation.

## Scaffold docs you must have read

Your own, from phase 1 — this is where understanding starts compounding:

- [ ] `docs/pipeline/explanation/seven-stages.md` — you need stage 3's input to know
      what shape the cache must present.
- [ ] `docs/pipeline/reference/stages.md`

---

## If several boxes are unchecked

The Postgres section is the gate. This phase is 1,650 lines of catalog work and it
is genuinely easy *if* the catalog is familiar and genuinely opaque if it is not.
Spend the days on level 2 first; unlike the Haskell floor, this one pays off
immediately — you will be reading catalog queries within the hour.
