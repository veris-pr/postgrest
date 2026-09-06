# PREREQUISITES — observability

The gate before Phase 11, the last study phase.

## Concept self-test

- [ ] You can explain the difference between a counter, a gauge, and a histogram,
      and when each is appropriate. → [`../../READING.md`](../../READING.md)
      *Level 7*
- [ ] You can read the Prometheus exposition format. → *Level 7*
- [ ] You can explain metric cardinality and why an unbounded label is a problem.
      → *Level 7*
- [ ] You can explain the Common/Combined Log Format field by field. → *Level 7*
- [ ] You can explain liveness versus readiness and what an orchestrator does
      with each. → *Level 8*
- [ ] You can explain why log *format* is a contract when operators parse it.
      → *Level 8*
- [ ] You can read a large Haskell sum type and a function that pattern-matches
      exhaustively over it. → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **All phases 1–10 green.** This is not a formality: the `Observation`
      vocabulary maps almost one-to-one onto the modules you studied, and the
      phase's central exercise is placing each constructor in its module. A gap
      anywhere upstream shows up here as an event you cannot explain — which is
      exactly what makes this a good final phase.
- [ ] The ability to reproduce Phase 10's failure states. Half this vocabulary
      only fires when something breaks.

## Read first

- [ ] [`README.md`](README.md) — the grouped vocabulary table, which doubles as a
      checklist of the whole study.

## Note

This phase is the study's closing self-assessment as much as it is a module. If
you can group all forty-odd observations by source module unaided, the previous
ten phases worked. If several are unplaceable, that is not a failure — it is a
precise, actionable list of what to revisit, and it is a much better answer than
a vague sense of having understood things.
