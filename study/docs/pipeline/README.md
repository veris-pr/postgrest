# docs — pipeline

**Phase:** 1 · **Study folder:** [`../../modules/pipeline/`](../../modules/pipeline/)

## Source of truth

- [`src/PostgREST/App.hs`](../../../src/PostgREST/App.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

None planned for this module.

### reference

| Doc | Status | Abstract |
|---|---|---|
| `rejection-points.md` | planned | Scope ledger: what each stage rejects and with which PGRST family. |
| `middleware.md` | planned | Scope ledger: the middleware stack in order. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `the-seven-stages.md` | planned | The request path, every boundary type named. **Diagram mandatory.** |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
