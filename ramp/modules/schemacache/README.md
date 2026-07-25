# schemacache

**Ports:** [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) (1,228 LOC —
the largest module in the project) ·
[`SchemaCache/Identifiers.hs`](../../../src/PostgREST/SchemaCache/Identifiers.hs) ·
[`Table.hs`](../../../src/PostgREST/SchemaCache/Table.hs) ·
[`Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs) ·
[`Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs) ·
[`Representations.hs`](../../../src/PostgREST/SchemaCache/Representations.hs)
**Phase:** 2
**Upstream commit ported against:** _(fill in when the phase opens)_

Docs: [`../../docs/schemacache/README.md`](../../docs/schemacache/README.md)

---

## What this module is

Everything the server knows about your database, loaded once from `pg_catalog` and
held in memory. PostgREST has no schema definition, no model layer, and no
migrations — the database *is* the API definition, and this module is how it finds
out what that definition says.

```
   pg_catalog                              SchemaCache
   ──────────                              ───────────
   pg_namespace  ┐
   pg_class      │                  ┌─ tables       (columns, PKs, updatable?)
   pg_attribute  ├─ big catalog ───▶ ├─ relationships (FK-derived, with cardinality)
   pg_constraint │     queries      ├─ routines      (params, volatility, returns)
   pg_proc       │                  ├─ representations (type ↔ media casts)
   pg_type       │                  ├─ media handlers
   pg_ts_config  ┘                  └─ timezones
```

Every later phase consumes this. `Plan` cannot resolve a column without it,
`Query` cannot escape an identifier it does not know, `Response` cannot generate
OpenAPI without it.

## Why this is phase 2 and not phase 3

Against pipeline order, deliberately. This is **the most concrete thing in the
system**: the inputs are real catalog queries, the outputs are rows you can look at
with your eyes, and you can check every single one in `psql` on day one. Nothing
about it requires anything else to work first.

Starting at the parser instead means starting with a component whose output you
cannot validate without the component that comes after it.

## Planned files

Build in dependency order — each depends only on the ones above it.

| File | Ports | Notes |
|---|---|---|
| [`identifiers.py`](../../pyrest/schemacache/identifiers.py) | `Identifiers.hs` | `QualifiedIdentifier`, `Schema`, `TableName`, `FieldName`. Small, and everything else names it |
| [`tables.py`](../../pyrest/schemacache/tables.py) | `Table.hs` | Tables, columns, PK/unique keys, insertable/updatable flags |
| [`relationships.py`](../../pyrest/schemacache/relationships.py) | `Relationship.hs` | FK-derived relationships and their cardinality; computed relations |
| [`routines.py`](../../pyrest/schemacache/routines.py) | `Routine.hs` | 147 LOC. Params, volatility, return type, media handlers |
| [`representations.py`](../../pyrest/schemacache/representations.py) | `Representations.hs` | Casts between Postgres types and media types |
| [`__init__.py`](../../pyrest/schemacache/__init__.py) | `SchemaCache.hs` | The loader: run the queries, decode, assemble |

## Key concepts to carry over

**Read the SQL before the Haskell.** The catalog queries are the substance of this
module; the Haskell around them is decoding. Extract each query, run it in `psql`
against a real database, and look at the rows. Trying to understand the decoder
first is backwards and slow.

**Upstream queries `pg_catalog` directly, not `information_schema`.** That is a
decision with reasons — `information_schema` is standardised, slower, and hides
things PostgREST needs. Understand the reasons before deciding whether to follow;
then follow.

**Relationship cardinality is inferred, not declared.** A foreign key plus the
uniqueness of the referenced and referencing columns determines whether a
relationship is one-to-many, many-to-one, one-to-one, or many-to-many through a
join table. This inference is the module's most interesting logic and the place
`Plan`'s disambiguation errors originate.

**Routines are not just functions.** Volatility decides whether a call runs in a
read-only transaction; the parameter list decides how the request body is mapped;
the return type decides whether the result is a scalar, a row, or a set. Getting
volatility wrong produces a phase-6 bug that looks like a transaction bug.

**Timezones live in the cache.** `dbTimezones` is loaded here and used by
`ApiRequest.userPreferences` for the `Prefer: timezone=` header
([`App.hs:206`](../../../src/PostgREST/App.hs)). Easy to miss; phase 3 needs it.

**The cache can be absent.** `Nothing` means loading, and the server answers
`PGRST002` rather than failing. Model "not loaded" explicitly, as phase 1 did.

## Parity traps

- **Search path and schema scope.** Only the schemas in `db-schemas` are exposed,
  and `db-extra-search-path` affects what queries can resolve. Loading everything
  in the database is a plausible mistake that produces wrong OpenAPI output and
  wrong error messages for hidden tables.
- **Views are not tables, but they are updatable sometimes.** Upstream computes
  insertable/updatable per relation, including for views with triggers or simple
  enough definitions. Do not assume "view ⇒ read-only".
- **Column order matters.** It determines CSV output order and OpenAPI property
  order. Preserve the catalog's `attnum` ordering rather than a dict's insertion
  order by accident.
- **Composite and array types.** A column's type is not always a scalar name.
  `Representations.hs` exists because of this.
- **Two FKs to the same table** must both be present and distinguishable, or phase
  4 cannot produce the ambiguity error. Make your test schema contain this case
  from the start.
- **M2M requires recognising the join table.** A table whose PK is exactly two FKs
  is a join table, and relationships flow through it.
- **`--dump-schema` is your parity gate.** Upstream has this flag; use it. Compare
  its output against yours for upstream's own fixture database — not a schema you
  invented, since matching upstream's fixtures is what makes later comparisons
  meaningful.

## Deliberately deferred

| Thing | To |
|---|---|
| Reloading the cache (`NOTIFY`, `SIGUSR1`, debounce) | phase 10 |
| The pool this loads through | phase 6, minimally; phase 10 fully |
| `SchemaCacheQueriedObs` / `SchemaCacheLoadedObs` observations | phase 11 |
| OpenAPI generation from the cache | phase 7 |

Phase 2 loads the cache once, at startup, synchronously, and dumps it. That is the
correct amount.
