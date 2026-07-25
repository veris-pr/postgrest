# docs — error

**Phase:** 7 · **Study folder:** [`../../modules/error/`](../../modules/error/)

## Source of truth

- [`src/PostgREST/Error.hs`](../../../src/PostgREST/Error.hs)
- [`src/PostgREST/Error/Types.hs`](../../../src/PostgREST/Error/Types.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `raise-a-structured-error-from-sql.md` | planned | Application-defined error contracts, in SQL. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `pgrst-codes.md` | planned | **The phase's main artifact.** Full ledger with reproductions. |
| `error-families.md` | planned | Scope ledger: the families and their prefix ranges. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `errors-carry-remediation.md` | planned | Why 713 lines of error rendering is a design choice. |
| `error-body-shape.md` | planned | The four fields, when each is populated, what clients may rely on. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
