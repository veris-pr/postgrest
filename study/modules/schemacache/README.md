# schemacache — everything PostgREST knows about your database

**Covers:** [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) (1,228) ·
[`Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs) (147) ·
[`Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs) (73) ·
[`Identifiers.hs`](../../../src/PostgREST/SchemaCache/Identifiers.hs) (65) ·
[`Table.hs`](../../../src/PostgREST/SchemaCache/Table.hs) (58) ·
[`Representations.hs`](../../../src/PostgREST/SchemaCache/Representations.hs) (29)
— 1,600 LOC
**Phase:** 2

PostgREST's entire worldview, loaded from `pg_catalog` at startup and on reload.
It cannot embed a resource it has no relationship for, call a function it has not
catalogued, or coerce a value whose type it does not know.

**This phase looks boring and is load-bearing.** It is mostly SQL wearing
Haskell. Nearly every confusion in Phases 4 and 5 traces back to something
skimmed here, which is why it comes second — before the parser, before the
planner — despite not being second in the pipeline.

---

## The worldview, as a record

[`SchemaCache.hs:81`](../../../src/PostgREST/SchemaCache.hs) — read this
declaration first. Seven fields, and they are the complete list of things
PostgREST can know:

```haskell
data SchemaCache = SchemaCache
  { dbTables           :: TablesMap            -- tables, views, their columns
  , dbRelationships    :: RelationshipsMap     -- how they connect  ← the interesting one
  , dbRoutines         :: RoutineMap           -- functions callable via /rpc
  , dbRepresentations  :: RepresentationsMap   -- custom type ↔ text casts
  , dbMediaHandlers    :: MediaHandlerMap      -- who renders which media type
  , dbTimezones        :: TimezoneNames        -- valid tz names, for validation
  , dbTablesFuzzyIndex :: TablesFuzzyIndex     -- "did you mean…?" on 404
  }
```

Anything PostgREST appears to know that is not in this record comes from the
request or the config. That is a surprisingly powerful check on any theory you
form in later phases.

---

## Relationships — the conceptual core

[`Relationship.hs:42`](../../../src/PostgREST/SchemaCache/Relationship.hs):

| Cardinality | Meaning | Detected from |
|---|---|---|
| `M2O` | many-to-one — the FK side | a foreign key constraint |
| `O2M` | one-to-many — the referenced side | the same FK, inverted |
| `O2O` | one-to-one (carries `isParent`) | FK plus a uniqueness guarantee |
| `M2M Junction` | many-to-many through a junction table | a table whose FKs compose two relationships |

Plus `ComputedRelationship`
([`Relationship.hs:30`](../../../src/PostgREST/SchemaCache/Relationship.hs)) — a
relationship defined by a *function*, not a constraint.

**Every relationship is derived, never declared.** PostgREST infers all of this
from constraints you already have. That is the project's central design bet, and
it is also the source of its most confusing errors: ambiguity when two foreign
keys connect the same pair of tables is a *consequence* of inference, not an
oversight.

---

## What each file is for

| File | Role | Read it for |
|---|---|---|
| `SchemaCache.hs` | the catalog queries and assembly | The SQL. This is 1,228 lines of mostly-SQL — extract and run it |
| `Relationship.hs` | the cardinality taxonomy | Small, dense, essential. Read first |
| `Routine.hs` | functions, params, volatility, media handlers | Explains RPC semantics and why `Inv`/`InvRead` exist |
| `Table.hs` | `Table`, `Column`, and their maps | Note `ColumnMap` is *insertion-ordered* — column order is a contract |
| `Identifiers.hs` | `QualifiedIdentifier`, `RelIdentifier` | The type that prevents schema/table confusion everywhere else |
| `Representations.hs` | custom type ↔ text conversions | 29 lines; explains "data representations" in the docs |

---

## Key concepts

**Loaded once, replaced wholly.** The cache is not incrementally updated. A
reload builds a new one and swaps it. That single fact explains the debouncer,
the `NOTIFY` protocol, and most of Phase 10.

**Views are harder than tables.** PostgREST resolves relationships *through*
views by tracing their source columns. This is a large part of `SchemaCache.hs`'s
size and the source of a whole class of "why can't I embed through this view"
questions.

**The fuzzy index exists for error messages.** `dbTablesFuzzyIndex` powers "did
you mean?" hints on unknown tables. Nice detail: the *quality of errors* got its
own field in the core data structure.

**Media handlers are per (relation, media type).** Functions can declare
themselves as renderers for a media type. This is why `Accept: text/csv` can be
answered by user code — and it links `SchemaCache` to Phase 7.

---

## Traps

- **Skimming.** The most expensive mistake available in this study. The file is
  long and looks mechanical, and phases 4 and 5 are built entirely on top of it.
- **Reading the SQL instead of running it.** Extract the catalog queries and run
  them in `psql` against the fixture database. Reading a query's *output* teaches
  more per minute than reading the query — this is the module's single best
  technique.
- **Assuming `pg_catalog` is stable across versions.** It is not, which is why
  `Config/PgVersion.hs` exists. Some queries are version-gated; note where.
- **Missing the ordering guarantee.** `ColumnMap` is insertion-ordered
  (`InsOrdHashMap`, [`Table.hs:58`](../../../src/PostgREST/SchemaCache/Table.hs)).
  Column order in responses is deliberate, not incidental.
- **Confusing `RelIdentifier` with `QualifiedIdentifier`.** The former adds
  `RelAnyElement` for polymorphic function arguments
  ([`Identifiers.hs:22`](../../../src/PostgREST/SchemaCache/Identifiers.hs)).
- **Thinking permissions live here.** They do not — PostgREST delegates
  authorization to PostgreSQL roles and RLS. What the cache holds is *structure*.
  Phase 6 covers who is allowed to see it.

---

## Docs

[`../../docs/schemacache/`](../../docs/schemacache/)
