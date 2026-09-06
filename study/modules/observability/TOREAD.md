# TOREAD — observability

Phase 11's reading slice. The lightest external reading in the study — the
primary text is in the repository.

---

## Before predicting (stage 1)

**Your own earlier docs — all of them.** This prediction is a recall exercise
across the whole study. Skim your explanation docs from phases 1–10 and list what
each module could plausibly report.

**Nothing external.** Reading about observability first would let you predict
from a textbook rather than from PostgREST, which defeats the exercise.

---

## Before `Observation.hs` (stage 2)

**Source:**
- [`Observation.hs`](../../../src/PostgREST/Observation.hs) — all 70 lines.
  **Before any rendering code.** This ordering is the whole method for this
  phase.

---

## Before the trace exercise (stage 3)

**Your own earlier docs:**
- [`../../docs/pipeline/explanation/the-seven-stages.md`](../../docs/pipeline/explanation/the-seven-stages.md)
  — the request path whose events you are about to follow. Written in Phase 1;
  this is the last time you use it, and it is a fair test of how well it was
  written.

---

## Before `Logger.hs` (stage 4)

**From [`../../READING.md`](../../READING.md):**
- *Level 7 — Observability*: the Apache HTTP Server documentation on the
  Common/Combined Log Format. Short; you need the field order exactly.

**Source:**
- [`Logger.hs`](../../../src/PostgREST/Logger.hs) and
  [`Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs).

**From this repository:**
- [`test/io/`](../../../test/io/) — `grep` for log assertions. These are the
  byte-level format contract.
- [`test/observability/`](../../../test/observability/) — upstream's own
  observability tests. Directly relevant, and easy to overlook.

---

## Before `Metrics.hs` (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 7*: the Prometheus documentation on exposition format and metric types.
  Enough to read `/metrics` output and to argue about counter-versus-gauge
  choices.

**Source:**
- [`Metrics.hs`](../../../src/PostgREST/Metrics.hs).

---

## Before `Admin.hs` (stage 6)

**Source:**
- [`Admin.hs`](../../../src/PostgREST/Admin.hs) — 68 lines.
- [`Client.hs`](../../../src/PostgREST/Client.hs) — re-read from Phase 10; it is
  the client for these endpoints.

**Your own earlier docs:**
- [`../../docs/runtime/explanation/state-and-recovery.md`](../../docs/runtime/explanation/state-and-recovery.md)
  — you need Phase 10's states to make `/live` and `/ready` disagree on purpose.

---

## Before the design judgement (stage 7)

**From [`../../READING.md`](../../READING.md):**
- *Level 7*: Majors, Fong-Jones & Miranda, *Observability Engineering* — the
  framing chapters only, and only if you want the wider vocabulary for your
  argument. Optional: your own ten phases of evidence are the stronger input
  here, and a judgement grounded in this codebase beats one borrowed from a book.

---

## For Phase 12

**From this repository, read properly now:**
- [`CONTRIBUTING.md`](../../../CONTRIBUTING.md)
- [`DEVELOPMENT.md`](../../../DEVELOPMENT.md) — all 34 KB this time, including
  the build and release sections you skipped in Phase 0.
- Recent merged pull requests upstream, especially in modules you documented.

**From [`../../READING.md`](../../READING.md):**
- *Level 8*: the contribution material. Now it applies.

---

## Docs you will write

In [`../../docs/observability/`](../../docs/observability/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `one-event-many-renderings.md` | explanation | The design worth stealing, and **your judgement** of the trade |
| `live-versus-ready.md` | explanation | What each endpoint promises; what an orchestrator should do |
| `observations.md` | reference | Scope ledger: all ~40 constructors, grouped, with renderings |
| `metrics.md` | reference | Scope ledger: every metric — **and** the observations that produce none |
| `log-lines.md` | reference | Scope ledger: formats and level gating |
| `read-postgrest-logs.md` | how-to | Operational documentation projects rarely have |

**This is the last module.** After it, the final ledger in
[`TODO.md`](TODO.md) closes the study: re-run every corpus, re-sync every doc,
and write the retrospective on which predictions were most wrong and why. That
retrospective is the single most useful thing to hand to the next person who
tries this.
