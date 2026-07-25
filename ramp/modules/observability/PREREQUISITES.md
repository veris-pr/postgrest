# PREREQUISITES — observability (phase 11)

Unaided, before phase 11 opens. The lightest gate in the project: by now most of the events
exist in your port and this phase is largely wiring.

---

## Working prerequisites

- [ ] **Phase 10 green.** `NOTIFY` makes a table queryable and you predicted the delay;
      admin endpoints match including during a slow load; upstream's reload and replica
      tests pass.
- [ ] Phase 10 left an observer slot in `AppState` and a metrics slot on the admin socket.
- [ ] Phase 7's `Server-Timing` header appears (with unreal values) — this phase makes them
      real.
- [ ] Phase 1's role-before-error-path capture is intact — `ResponseObs` needs it.
- [ ] Phase 8's SIEVE cache reports hits, misses, and evictions internally.
- [ ] `probe run --all` green for phases 0–10.

## Observability as a subject

- [ ] You can explain the difference between a log line and a metric — what question each
      answers, and why you would not use one for the other's job.
- [ ] You can explain what a Prometheus counter, gauge, and histogram are, and when each
      fits. → `prometheus-client` docs
- [ ] You can explain why metric names and labels are a public contract, and what breaks
      when one is renamed.
- [ ] You can explain the Apache common and combined log formats, field by field, including
      what stands in for an absent value.
- [ ] You can explain what `Server-Timing` is for and how a browser surfaces it.
      → [level 6](../../READING.md#level-6--http-as-a-contract)

## Design

- [ ] You can explain why routing every event through **one sum type** is better than a
      hundred ad-hoc log calls — name two things it makes possible.
- [ ] You can explain why filtering by log level belongs at the **sink** rather than the
      source, and what couples to what if you get it backwards.
- [ ] You can explain why the observer is injected rather than imported, and what that
      enables for testing.

## Reading Haskell

- [ ] You can read a 38-constructor sum type and use it as an exhaustive checklist.
      → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read `prometheus-client` usage in Haskell well enough to extract metric names,
      types, and labels. → level 1
- [ ] You can read `fast-logger` usage well enough to see what is emitted at which level.
      → level 1

## Concepts specific to this module

- [ ] You can name three observations you expect to exist, from having built phases 2, 6, 8,
      and 10 — and say what produces each. If you cannot, re-read your own
      `In PostgREST` sections; the events are ones you deferred yourself.
- [ ] You can explain why some observations belong to both sinks.

## Scaffold docs you must have read

- [ ] `docs/runtime/reference/app-state.md` — the observer lives there, and most metrics
      report on that state.
- [ ] `docs/response/reference/response-headers.md` — `Server-Timing` is a row there.
- [ ] `docs/pipeline/explanation/seven-stages.md` — the five `Server-Timing` values are the
      stages you mapped in phase 1.
- [ ] **Every `In PostgREST` section you have written.** This is the last build phase, and
      the final ledger sweep asks you to make good on everything deferred across all of
      them. Reading them now tells you the size of that sweep before you start.

---

## If several boxes are unchecked

Few will be. The one thing worth doing before opening this phase is the last item above:
re-read your own `In PostgREST` sections end to end. This is the phase where twelve phases
of deferrals come due, and the final ledger sweep is the project's honesty check — knowing
its size in advance is the difference between finishing and abandoning it.
