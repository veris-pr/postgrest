# docs — plan

**Phase:** 4 · **Study folder:** [`../../modules/plan/`](../../modules/plan/)

## Source of truth

- [`src/PostgREST/Plan.hs`](../../../src/PostgREST/Plan.hs)
- [`src/PostgREST/Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs)
- [`src/PostgREST/Plan/ReadPlan.hs`](../../../src/PostgREST/Plan/ReadPlan.hs)
- [`src/PostgREST/Plan/MutatePlan.hs`](../../../src/PostgREST/Plan/MutatePlan.hs)
- [`src/PostgREST/Plan/CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs)
- [`src/PostgREST/Plan/Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `read-a-plan-tree-from-sql.md` | planned | Reconstructing the tree from a trace. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `planner-errors.md` | planned | Scope ledger: every PGRST code, with a reproducing request. |
| `plan-types.md` | planned | Scope ledger: the ActionPlan taxonomy and every Coercible* type. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `the-embedding-tree.md` | planned | The structure Phase 5 walks. **Diagram mandatory.** |
| `coercion.md` | planned | CoercibleField, and why the generated SQL is full of casts. |
| `disambiguation.md` | planned | Why ambiguity is an error; the rules; the hint forms. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
