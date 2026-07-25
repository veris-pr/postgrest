# docs — schemacache

**Phase:** 2 · **Study folder:** [`../../modules/schemacache/`](../../modules/schemacache/)

## Source of truth

- [`src/PostgREST/SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs)
- [`src/PostgREST/SchemaCache/Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs)
- [`src/PostgREST/SchemaCache/Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs)
- [`src/PostgREST/SchemaCache/Table.hs`](../../../src/PostgREST/SchemaCache/Table.hs)
- [`src/PostgREST/SchemaCache/Identifiers.hs`](../../../src/PostgREST/SchemaCache/Identifiers.hs)
- [`src/PostgREST/SchemaCache/Representations.hs`](../../../src/PostgREST/SchemaCache/Representations.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `run-the-catalog-queries-yourself.md` | planned | Extracting and running PostgREST's own catalog SQL. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `relationship-kinds.md` | planned | Scope ledger: every cardinality and its detection rule. |
| `cache-fields.md` | planned | Scope ledger: all seven SchemaCache fields and what each enables. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `catalog-to-cache.md` | planned | Catalog tables through queries to cache fields. **Diagram mandatory.** |
| `relationships-through-views.md` | planned | How inference traces view columns, and what breaks it. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
