# TODO — schemacache

Phase 2. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the
same commit.

Delegable: individual decoders after you have hand-written `identifiers` and
`tables`. **Not** the relationship inference in `relationships.py`.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 1 green: server boots, `probe run corpus/phase-1/` all
      `NOT-IMPLEMENTED`, docs done

## Predict

- [ ] Answer the four questions in [`HOWTO.md`](HOWTO.md) §0, committed before
      reading any source
- [ ] Annotate what you got wrong after reading

## Test schema

- [ ] SQL fixture with: plain FK, **two FKs to the same table**, join table, unique
      FK (O2O), plain view, view with `INSTEAD OF` trigger, `STABLE`/`VOLATILE`/
      `SETOF` functions, composite-typed column, array-typed column
      — *accept:* one file, applied by a pytest fixture, and you can say which part
        of the cache each object lands in

## Catalog queries by hand

- [ ] Extract every catalog query from
      [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) into a scratch file
      — *accept:* count them; the count goes in the ledger
- [ ] Run each in `psql` against the test schema and record what it returns
      — *accept:* `reference/catalog-queries.md` has a row per query
- [ ] Note which queries are parameterised (schema list, PG version)
      — *accept:* each such query's parameters are named in the ledger

## identifiers.py

- [ ] `QualifiedIdentifier`, `Schema`, `TableName`, `FieldName`
      — *accept:* frozen, hashable, usable as a dict key; round-trips a
        schema-qualified name

## tables.py

- [ ] `Column` — name, type, nullability, default, `attnum` position
      — *accept:* ordering preserved from the catalog, tested explicitly
- [ ] `Table` — columns, PK, unique constraints
      — *accept:* matches `\d` output for every table in the fixture
- [ ] insertable / updatable computation, including for views
      — *accept:* the plain view and the trigger view differ, per upstream's rule,
        not per your guess

## relationships.py — **not delegable**

- [ ] `Cardinality` enum: O2M, M2O, O2O, M2M
- [ ] FK rows → relationships, both directions
      — *accept:* `projects`→`tasks` and `tasks`→`projects` both exist with
        different cardinality
- [ ] Cardinality inference as an explicit, readable decision
      — *accept:* you can explain the decision unaided; one test per cardinality
- [ ] Join-table recognition for M2M
      — *accept:* the fixture's join table produces an M2M relationship
- [ ] **Two FKs to one table produce two distinguishable relationships**
      — *accept:* a test asserts both exist and can be told apart; phase 4's
        ambiguity error depends on this
- [ ] Computed relations (functions acting as relationships)
      — *accept:* per `Relationship.hs`; if deferred, recorded in the ledger as
        `planned (phase 4)`

## routines.py

- [ ] `Routine` — name, params, volatility, return type, `SETOF`-ness
      — *accept:* the three fixture functions decode correctly; volatility is
        recorded because phase 6 branches on it
- [ ] Media handlers per routine
      — *accept:* per `Routine.hs`; ledger row either way

## representations.py

- [ ] Type ↔ media-type cast lookup
      — *accept:* the composite and array columns resolve

## The loader

- [ ] `load_schema_cache(conn, schemas, extra_search_path)` running every query
      — *accept:* one round of queries, assembled into one object
- [ ] `db_timezones` loaded — phase 3 needs it for `Prefer: timezone=`
      — *accept:* present in the cache; a comment says who consumes it
- [ ] Cache absent modelled explicitly; absent ⇒ `PGRST002`, not a crash
      — *accept:* a test hits the server with no cache and gets `PGRST002`
- [ ] Loaded at startup **before** the main socket opens, as
      [`App.hs:103`](../../../src/PostgREST/App.hs) does
      — *accept:* a test asserts the ordering
- [ ] Only configured schemas are loaded
      — *accept:* a table outside `db-schemas` is absent from the cache

## Parity gate

- [ ] `--dump-schema` producing the cache
- [ ] Canonical-form normalization for cache comparison, pure and tested
      — *accept:* lives with the other normalizers, same standard
- [ ] `probe run corpus/phase-2/` green against upstream's fixture database
      — *accept:* [`test/spec/fixtures/`](../../../test/spec/fixtures/) used, not a
        schema you invented
- [ ] `probe run --all` still green for phases 0–1

## Docs

- [ ] `explanation/what-the-server-must-know.md` — with `In PostgREST`
- [ ] `explanation/relationship-inference.md` — **diagram the cardinality decision**
- [ ] `reference/catalog-queries.md` — ledger, every query, port status
- [ ] `reference/cache-contents.md`
- [ ] `how-to/run-the-catalog-queries-by-hand.md`
- [ ] `tutorials/read-your-own-schema.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)

## Carried forward

- [ ] Anything you found but deferred is written into the owning module's TODO
      (reload → [`../runtime/TODO.md`](../runtime/TODO.md), OpenAPI →
      [`../response/TODO.md`](../response/TODO.md), observations →
      [`../observability/TODO.md`](../observability/TODO.md))
