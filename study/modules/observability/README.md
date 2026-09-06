# observability — one event vocabulary, many renderings

**Covers:** [`Logger.hs`](../../../src/PostgREST/Logger.hs) (259) ·
[`Metrics.hs`](../../../src/PostgREST/Metrics.hs) (124) ·
[`Observation.hs`](../../../src/PostgREST/Observation.hs) (70) ·
[`Admin.hs`](../../../src/PostgREST/Admin.hs) (68) ·
[`Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs) (48) — 569 LOC
**Phase:** 11

The last phase, and it contains the design decision most worth stealing.

`Observation.hs` is 70 lines and it is **the module to read first** — before
`Logger.hs`, before `Metrics.hs`. It defines a single ADT enumerating roughly
forty things that can *happen* in PostgREST, plus:

```haskell
type ObservationHandler = Observation -> IO ()
```

That is the whole interface. Nothing in the codebase logs directly or increments
a counter directly. Everything emits an `Observation`, and the handlers decide
what a log line is and what a metric is.

---

## Why that matters

Instrumentation is normally scattered: a `log.info` here, a counter increment
there, format strings inline with business logic. PostgREST inverted it. The
consequences are worth naming because they generalize far beyond this project:

- **The events are enumerable.** You can list everything the system can report by
  reading one 70-line file. Try that with scattered logging.
- **The renderings are swappable.** Log format, log level, and metrics are all
  decisions made at the handler, not at the call site.
- **The vocabulary is reviewable.** Adding an observation is a visible change to
  a type, so "what should we be reporting?" becomes a design conversation instead
  of an accident.
- **Type-checked exhaustiveness.** A new constructor forces every handler to
  decide what to do with it.

The cost: an extra indirection, and a large sum type that grows. Judge the trade
yourself — that judgement is this phase's deliverable.

---

## The vocabulary, grouped

Roughly forty constructors ([`Observation.hs:26`](../../../src/PostgREST/Observation.hs)):

| Group | Examples |
|---|---|
| Lifecycle | `AppStartObs` `AdminStartObs` `AppServerAddressObs` `WarpServerObs` `TerminationUnixSignalObs` |
| Fatal exits | `ExitUnsupportedPgVersion` `ExitDBNoRecoveryObs` `ExitDBFatalError` |
| Connection | `DBConnectedObs` `ConnectionRetryObs` |
| Schema cache | `SchemaCacheEmptyObs` `SchemaCacheErrorObs` `SchemaCacheQueriedObs` `SchemaCacheLoadedObs` |
| Listener | `DBListenStart` `DBListenFail` `DBListenRetry` `DBListenerGotSCacheMsg` `DBListenerGotConfigMsg` |
| Pool | `PoolInit` `PoolAcqTimeoutObs` `PoolRequest` `PoolRequestFullfilled` `PoolFlushed` `HasqlPoolObs` |
| Request | `QueryObs` `ResponseObs` |
| Config | `ConfigReadErrorObs` `ConfigInvalidObs` `ConfigSucceededObs` |
| JWT cache | `JwtCacheLookup Bool` `JwtCacheEviction` |
| Deprecation | `LegacyTargetNameWarningObs` |

Read that list as a map of everything the previous ten phases studied — each
group corresponds to a module you now know. It is a good final check on whether
the study covered the system.

---

## The renderings

| File | Renders observations as |
|---|---|
| `Logger.hs` | stderr log lines, gated by log level |
| `Logger/Apache.hs` | Common/Combined Log Format access lines |
| `Metrics.hs` | Prometheus counters and gauges |
| `Admin.hs` | the admin server — `/live`, `/ready`, `/metrics`, and reload endpoints (68 lines) |

---

## Traps

- **Reading `Logger.hs` first.** The vocabulary comes first; the renderings only
  make sense against it.
- **Assuming log format is cosmetic.** The Apache format is asserted by the io
  suite. It is a contract, because operators parse it.
- **Missing `JwtCacheLookup Bool`.** The boolean is hit-or-miss — that is the
  visibility you relied on in Phase 8.
- **Assuming metrics cover everything.** Not every observation becomes a metric.
  The subset chosen is a design decision worth cataloguing rather than assuming.
- **Skipping `Admin.hs` for being 68 lines.** It defines the liveness/readiness
  contract that every deployment depends on.
- **Confusing `/live` and `/ready`.** They answer different questions and can
  disagree — a server can be alive with an unloaded schema cache.

---

## Docs

[`../../docs/observability/`](../../docs/observability/)
