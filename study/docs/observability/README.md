# docs — observability

**Phase:** 11 · **Study folder:** [`../../modules/observability/`](../../modules/observability/)

## Source of truth

- [`src/PostgREST/Observation.hs`](../../../src/PostgREST/Observation.hs)
- [`src/PostgREST/Logger.hs`](../../../src/PostgREST/Logger.hs)
- [`src/PostgREST/Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs)
- [`src/PostgREST/Metrics.hs`](../../../src/PostgREST/Metrics.hs)
- [`src/PostgREST/Admin.hs`](../../../src/PostgREST/Admin.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `read-postgrest-logs.md` | planned | Operational documentation projects rarely have. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `observations.md` | planned | Scope ledger: all ~40 constructors, grouped, with renderings. |
| `metrics.md` | planned | Scope ledger: every metric, and the observations that produce none. |
| `log-lines.md` | planned | Scope ledger: formats and level gating. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `one-event-many-renderings.md` | planned | The design worth stealing, and your judgement of the trade. |
| `live-versus-ready.md` | planned | What each endpoint promises; what an orchestrator does with each. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
