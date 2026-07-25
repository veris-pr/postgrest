# TOREAD — observability (phase 11)

The last build phase's slice. Short, because by now you have built most of what these
events describe.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. Guess the count; the gap is calibration, as in phase 7.

## Before cataloguing the observations

**Project docs:**

- [`docs/references/observability.rst`](../../../docs/references/observability.rst) —
  upstream's own account of logs and metrics. Read it, then check against the source. Metric
  documentation drifts particularly easily, so this is a good doc-bug hunt
  ([`../../PLAN.md`](../../PLAN.md) §7).

**Support:**

- `prometheus-client` docs (Python) — counters, gauges, histograms, and label conventions.
- The Apache common and combined log format definitions — field order and the `-`
  placeholder.

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Observation.hs`](../../../src/PostgREST/Observation.hs) | — | **all 38 constructors.** Read every one and build the table: producer, sink, level. This is the phase's deliverable and an unusually good map of the whole server |
| 2 | [`Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs) | small | exact field order |
| 3 | [`Logger.hs`](../../../src/PostgREST/Logger.hs) | 259 | observation → line, and **where level filtering happens** |
| 4 | [`Metrics.hs`](../../../src/PostgREST/Metrics.hs) | 124 | metric names, types, labels |
| 5 | [`AppState.hs`](../../../src/PostgREST/AppState.hs) — `getObserver` only | small | how the observer is injected, re-read from phase 10 |
| 6 | [`App.hs:167`, `:223`, `:232–243`](../../../src/PostgREST/App.hs) | ~15 | `ResponseObs` with the role, `QueryObs`, and the comment explaining the double-emit |

Step 1 is most of the phase. Do it as a table, not as prose — and expect the pleasant
experience of recognising events from every phase you have built, which is the clearest
evidence that the phase ordering was right.

## Upstream tests, as specification

[`test/observability/`](../../../test/observability/) is a dedicated suite, which tells you
how seriously this is treated:

- [`Observation/MetricsSpec.hs`](../../../test/observability/Observation/MetricsSpec.hs) —
  metric names and values
- [`Observation/SchemaCacheSpec.hs`](../../../test/observability/Observation/SchemaCacheSpec.hs)
  — cache load observations
- [`Observation/JwtCache.hs`](../../../test/observability/Observation/JwtCache.hs) — hit,
  miss, eviction
- [`ObsHelper.hs`](../../../test/observability/ObsHelper.hs) — **how upstream captures
  observations in tests.** This is the argument for an injected observer, demonstrated

Plus [`test/spec/Feature/ObservabilitySpec.hs`](../../../test/spec/Feature/ObservabilitySpec.hs)
and [`test/spec/Feature/Query/ServerTimingSpec.hs`](../../../test/spec/Feature/Query/ServerTimingSpec.hs).

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before the metrics work

**Support:** `asyncpg` pool internals — specifically, what it *does not* expose that
`hasql-pool` does. Establish this early so the ledger's `out of scope` rows have real
reasons rather than being written at the end under time pressure.

## For phase 12 — read these before you finish

This is the last build phase, so the contribution track's reading is now due:

- [`../../CONTRIBUTING.md`](../../../CONTRIBUTING.md) — completely, again. Commit
  prefixes, self-contained commits, rebasing, tests and docs in the same commit as the
  code. **And the AI policy** ([`../../PLAN.md`](../../PLAN.md) §8).
- [`nix/tools/gitTools.nix`](../../../nix/tools/gitTools.nix) — the actual list of accepted
  commit-message prefixes.
- [`nix/README.md`](../../../nix/README.md) — you need the toolchain working to contribute.
- [`CHANGELOG.md`](../../../CHANGELOG.md) — skim the last two releases.
- **Five merged PRs** touching a module you ported, read fully including review comments.
  The comments teach the conventions `CONTRIBUTING.md` does not spell out.
- [`../../CODE_OF_CONDUCT.md`](../../../CODE_OF_CONDUCT.md).

---

## Prerequisite scaffold docs

- [`docs/runtime/reference/app-state.md`](../../docs/runtime/README.md) — the observer lives
  there; most metrics report on that state.
- [`docs/pipeline/explanation/seven-stages.md`](../../docs/pipeline/README.md) — the five
  `Server-Timing` values are those stages.
- [`docs/response/reference/response-headers.md`](../../docs/response/README.md) —
  `Server-Timing` is a row there.
- **Every `In PostgREST` section you have written**, end to end. The final ledger sweep
  makes good on everything they deferred, and reading them first tells you its size.

---

## Docs you will write

Phase 11 is open until all seven are off `planned` in
[`../../docs/observability/README.md`](../../docs/observability/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `one-vocabulary-two-sinks.md` | explanation | Why one sum type beats scattered log calls — and your guessed-versus-real count. `In PostgREST`. |
| `what-to-log-and-what-to-count.md` | explanation | **The rule**, extracted from the table before either sink was written. |
| `observations.md` | reference | **Scope ledger, all 38** — producer, level, sink, port status. |
| `metrics.md` | reference | **Scope ledger:** every metric, type, labels, and every `out of scope` with its reason. |
| `log-formats.md` | reference | Levels and the Apache fields. |
| `trace-an-event-to-a-metric.md` | how-to | One event, source → log line → metric value, concretely. |
| `watch-the-server-talk.md` | tutorial | **Last doc of the project.** Run at each level and watch what appears. Clean checkout. |

And then the final ledger sweep in [`TODO.md`](TODO.md) — the project's honesty check, and
the last thing that stands between "a rebuild with documented gaps" and "a rebuild that
quietly overstated itself".
