# docs — runtime

**Phase:** 10 · **Study folder:** [`../../modules/runtime/`](../../modules/runtime/)

## Source of truth

- [`src/PostgREST/AppState.hs`](../../../src/PostgREST/AppState.hs)
- [`src/PostgREST/Listener.hs`](../../../src/PostgREST/Listener.hs)
- [`src/PostgREST/Debounce.hs`](../../../src/PostgREST/Debounce.hs)
- [`src/PostgREST/Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs)
- [`src/PostgREST/Unix.hs`](../../../src/PostgREST/Unix.hs)
- [`src/PostgREST/Network.hs`](../../../src/PostgREST/Network.hs)
- [`src/PostgREST/Cors.hs`](../../../src/PostgREST/Cors.hs)
- [`src/PostgREST/TimeIt.hs`](../../../src/PostgREST/TimeIt.hs)
- [`src/PostgREST/Client.hs`](../../../src/PostgREST/Client.hs)
- [`src/PostgREST/Version.hs`](../../../src/PostgREST/Version.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `diagnose-a-stale-schema-cache.md` | planned | Operationally the most useful thing in this study. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `reload-triggers.md` | planned | Scope ledger: every trigger and what it reloads. |
| `appstate-fields.md` | planned | Scope ledger: every field, what mutates it, when. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `reload-without-restart.md` | planned | NOTIFY to swapped cache. **Sequence diagram mandatory.** |
| `state-and-recovery.md` | planned | Healthy, degraded, recovering. **State diagram mandatory.** |
| `why-the-listener-is-separate.md` | planned | The dedicated connection, and what a dead listener means. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
