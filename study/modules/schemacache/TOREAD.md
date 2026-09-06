# TOREAD — schemacache

Phase 2's reading slice. Heavier on PostgreSQL than on Haskell.

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/pipeline/explanation/the-seven-stages.md`](../../docs/pipeline/explanation/the-seven-stages.md)
  — where the cache enters the pipeline, and that the planner takes it as a pure
  argument.
- [`../../docs/probe/explanation/predict-then-check.md`](../../docs/probe/explanation/predict-then-check.md)
  — the reminder you need before a phase this tempting to read first.

**Nothing else.** The prediction is supposed to be made from your existing model.

---

## Before reading `Relationship.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the manual's *System Catalogs* chapter, specifically
  `pg_class`, `pg_attribute`, `pg_constraint`, `pg_namespace`. Read it as
  reference, not cover to cover — but read the `pg_constraint` entry properly,
  including `conkey`/`confkey`.

**Source:**
- [`Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs) — all
  73 lines.

---

## Before the query extraction (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual on CTEs (`WITH` queries), including the
  materialization rules. `SchemaCache.hs` leans on them heavily.

**From this repository:**
- [`test/io/fixtures/`](../../../test/io/fixtures/) and
  [`test/spec/fixtures/`](../../../test/spec/fixtures/) — the schemas you will be
  querying. Read `schema.sql` before you query it; knowing the fixture makes the
  catalog output legible instead of mysterious.

**Source:**
- [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) — the query
  definitions. A query at a time, not top to bottom.

---

## Before the view-inference work (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual on views and `pg_rewrite` / `pg_depend` — how a
  view's dependency on its source columns is recorded.

**External:**
- postgrest.org — the "Resource Embedding" page, particularly the sections on
  embedding through views and on disambiguation. **Now** it is safe to read: you
  have your own model to compare it against, and any gap between the docs and the
  source is a finding rather than a contamination.

---

## Before `Routine.hs` (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual, Part V — function definition, argument modes,
  `RETURNS TABLE` vs `SETOF`, and volatility categories.

**Source:**
- [`Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs) — all of it.
- [`ApiRequest/Types.hs:51`](../../../src/PostgREST/ApiRequest/Types.hs) — the
  `InvokeMethod` definition only, to connect volatility to HTTP semantics.

---

## Alongside, when something surprises you

- [`CHANGELOG.md`](../../../CHANGELOG.md) — `grep` for "relationship",
  "embedding", "view". Much of this module's complexity is accumulated fixes, and
  the entry usually names the case that forced it.
- `git log -p -- src/PostgREST/SchemaCache.hs` — the history explains the shape
  better than the current state does.
- [`test/spec/Feature/Query/`](../../../test/spec/Feature/Query/) — the embedding
  specs state intent more plainly than the implementation.

---

## Deliberately not yet

- `Plan.hs` — how relationships get *used* is Phase 4. Reading it now will make
  you study the wrong half of the resolution logic.
- `SqlFragment.hs` / `QueryBuilder.hs` — Phase 5.
- postgrest.org's full reference. The embedding page only.

---

## Docs you will write

In [`../../docs/schemacache/`](../../docs/schemacache/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `catalog-to-cache.md` | explanation | The pipeline from catalog tables to cache fields. **Diagram mandatory.** |
| `relationships-through-views.md` | explanation | The inference mechanism and what breaks it — the highest-value doc in this module |
| `relationship-kinds.md` | reference | Scope ledger: every cardinality, its detection rule |
| `cache-fields.md` | reference | Scope ledger: all seven fields and what each enables |
| `run-the-catalog-queries-yourself.md` | how-to | Repeatable extraction procedure |

**`relationship-kinds.md` and `catalog-to-cache.md` become required reading for
Phases 4 and 5.** You will not be able to follow the planner's disambiguation
logic without them, and re-deriving it there costs far more than writing it here.
