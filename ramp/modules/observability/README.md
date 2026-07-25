# observability

**Ports:** [`Observation.hs`](../../../src/PostgREST/Observation.hs) ·
[`Logger.hs`](../../../src/PostgREST/Logger.hs) (259) ·
[`Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs) ·
[`Metrics.hs`](../../../src/PostgREST/Metrics.hs) (124)
**Phase:** 11 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/observability/README.md`](../../docs/observability/README.md)

---

## What this module is

One vocabulary, two sinks.

```
                    ┌──────────────────────┐
   everything ─────▶│  Observation         │  38 constructors.
   in the server    │  (one sum type)      │  The complete list of things
                    └──────┬───────┬───────┘  this server says about itself.
                           │       │
                    ┌──────▼──┐ ┌──▼────────┐
                    │ Logger  │ │  Metrics  │
                    │ (lines) │ │ (counters)│
                    └─────────┘ └───────────┘
```

**Reading [`Observation.hs`](../../../src/PostgREST/Observation.hs) is the fastest way to
learn what the maintainers think matters.** It is 38 constructors covering startup, pool,
schema cache, listener, JWT cache, queries, config, signals, and responses — an explicit,
reviewable inventory of the server's self-knowledge. Most codebases have this scattered
across a hundred ad-hoc log calls; here it is one type, which is why upstream can have a
whole test suite ([`test/observability/`](../../../test/observability/)) asserting on it.

By this phase most of the *events* already exist in your port — phases 2, 6, 8, and 10
produced them and deferred the reporting here. This phase is largely wiring, and that is a
sign the earlier phases were structured correctly.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`observation.py`](../../pyrest/observability/observation.py) | `Observation.hs` | All 38 as a union. Mechanical, delegable, and the ledger comes from it |
| [`apache.py`](../../pyrest/observability/apache.py) | `Logger/Apache.hs` | Apache common/combined formatting |
| [`logger.py`](../../pyrest/observability/logger.py) | `Logger.hs` | Observation → log line, at the configured level |
| [`metrics.py`](../../pyrest/observability/metrics.py) | `Metrics.hs` | Prometheus collectors for pool, schema cache, JWT cache |

## Key concepts to carry over

**The observer is a function, injected.** `AppState.getObserver` returns it, and every
module calls it rather than logging directly. That indirection is what allows the test
suite to capture observations, and it is why the port must thread an observer rather than
importing a logger.

**Some observations go to both sinks, some to one.** `PoolRequest` is a metric;
`AppStartObs` is a log line; `SchemaCacheLoadedObs` carries a duration and is plausibly
both. The rule upstream follows is worth extracting explicitly — that is this module's
second explanation doc.

**Log level filtering happens at the sink, not the source.** Events are always produced;
the logger decides whether to emit. Filtering at the source would make the metrics depend
on the log level.

**`ResponseObs` carries the role** — including on failed requests, which is why phase 1
captured the role before the error path. That decision, made ten phases ago, pays off here.

**`QueryObs` is emitted twice on some paths.** Upstream's own comment in
[`App.hs:232`](../../../src/PostgREST/App.hs) explains why and calls it a refactoring debt.
Port the behaviour; note the debt in your `In PostgREST` section rather than fixing it.

**`HasqlPoolObs` wraps the driver's own observations.** `asyncpg` does not expose an
equivalent, so this is a genuine gap — record it as a simplification with what is lost.

## Parity traps

- **Log line format is compared textually.** Apache common/combined has an exact field
  order and specific placeholders for absent values (`-`).
- **Metric names and labels are the contract.** A renamed metric breaks dashboards, so
  they are as much parity surface as HTTP headers.
- **`Server-Timing` values become real here.** Phase 7 made the header appear; this phase
  makes the numbers mean something.
- **Timestamps and durations must be normalized** for comparison. Extend
  `probe/normalize.py` rather than special-casing.
- **The pool metrics depend on `asyncpg` internals** you may not be able to reach. Record
  what is unavailable.
- **Log output goes to stderr or stdout** per upstream's choice, and
  [`Main.hs`](../../../main/Main.hs)'s line buffering exists so the ordering is stable —
  which is why phase 1 ported it.
- **38 is the count in this checkout.** Verify it; upstream adds observations, and a count
  that has drifted means this README needs updating.

## Deliberately deferred

Nothing. This is the last build phase — anything not done here is recorded as `out of
scope` in the ledger, with a reason, or carried into phase 12 as a contribution
opportunity.
