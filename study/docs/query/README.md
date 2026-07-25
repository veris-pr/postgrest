# docs — query

**Phase:** 5 · **Study folder:** [`../../modules/query/`](../../modules/query/)

## Source of truth

- [`src/PostgREST/Query/SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs)
- [`src/PostgREST/Query/QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs)
- [`src/PostgREST/Query/Statements.hs`](../../../src/PostgREST/Query/Statements.hs)
- [`src/PostgREST/Query/PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs)
- [`src/PostgREST/Query.hs`](../../../src/PostgREST/Query.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `read-generated-sql.md` | planned | Reading deep generated SQL without losing the thread. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `operators-to-sql.md` | planned | Scope ledger: every operator and the SQL it emits. |
| `sql-fragments.md` | planned | Scope ledger: the pgFmt* vocabulary. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `how-embedding-becomes-sql.md` | planned | **The most valuable document in this study.** Diagram mandatory. |
| `identifiers-vs-values.md` | planned | The escaping/parameter boundary, with traced examples of both. |
| `the-source-cte.md` | planned | pgrst_source, mutations, and the two return= modes. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
