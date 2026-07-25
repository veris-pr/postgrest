# TOREAD — runtime

Phase 10's reading slice. Short — this phase is weighted toward experiments.

---

## Before predicting (stage 1)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the manual on `LISTEN`, `NOTIFY`, and `UNLISTEN`. Read
  the delivery guarantees carefully; question 6 of the prediction set is exactly
  about them.

**Your own earlier docs:**
- [`../../docs/config/explanation/reloadable-vs-restart.md`](../../docs/config/explanation/reloadable-vs-restart.md)
- [`../../docs/schemacache/explanation/catalog-to-cache.md`](../../docs/schemacache/explanation/catalog-to-cache.md)
  — reload rebuilds exactly what this describes.

---

## Before `AppState.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 0 — Haskell*: `IORef`, `MVar`, and `STM` — enough to read them, not to
  design with them. Diehl's notes are sufficient.

**Source:**
- [`AppState.hs`](../../../src/PostgREST/AppState.hs) — the record first, then
  `schemaCacheLoader`.

---

## Before `Listener.hs` (stage 4)

**Source:**
- [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) — 19 lines, first.
- [`Listener.hs`](../../../src/PostgREST/Listener.hs) — 118 lines.

**External:**
- postgrest.org — the schema-reloading page. Read after your own prediction; note
  whether it documents the listener-down case.

---

## Before the failure experiments (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 8*: the retry/backoff material in any of the reliability sources — you
  need the vocabulary (jitter, capped exponential) to describe what you observe.

**From this repository:**
- [`test/io/test_io.py`](../../../test/io/test_io.py) — `grep` for pool,
  recovery, and timeout tests. Upstream has already written experiments similar
  to the ones you are about to run, and reading them first will suggest cases.
- [`compose.yaml`](../../../compose.yaml) — so you know exactly what you are
  stopping and restarting.

---

## Before signals (stage 7)

**Source:**
- [`Unix.hs`](../../../src/PostgREST/Unix.hs) — 53 lines.
- [`App.hs:82 run`](../../../src/PostgREST/App.hs) — re-read from Phase 1. The
  lifecycle half of that file, which you deliberately skimmed then, is this
  phase's subject.

---

## Before the small modules (stage 8)

**Source:**
- [`Network.hs`](../../../src/PostgREST/Network.hs),
  [`Cors.hs`](../../../src/PostgREST/Cors.hs),
  [`Version.hs`](../../../src/PostgREST/Version.hs),
  [`TimeIt.hs`](../../../src/PostgREST/TimeIt.hs),
  [`Client.hs`](../../../src/PostgREST/Client.hs).
- [`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) — dense (GADTs, STM).
  Read it as a self-contained algorithm.

**Background, only if `Sieve` interests you:**
- The SIEVE eviction-algorithm paper — *search by name; it is a recent cache
  eviction policy*. Optional: PostgREST's use of it is not on the critical path
  for understanding the system.

---

## Deliberately not yet

- `Logger.hs`, `Metrics.hs`, `Observation.hs`, `Admin.hs` — Phase 11. You will
  be *reading* logs constantly in this phase; how they are produced is next.

---

## Docs you will write

In [`../../docs/runtime/`](../../docs/runtime/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `reload-without-restart.md` | explanation | **Sequence diagram mandatory.** The full path from `NOTIFY` to a swapped cache |
| `state-and-recovery.md` | explanation | **State diagram mandatory.** Healthy → degraded → recovering |
| `why-the-listener-is-separate.md` | explanation | The dedicated connection, and what a dead listener means |
| `reload-triggers.md` | reference | Scope ledger: every trigger and what it reloads |
| `appstate-fields.md` | reference | Scope ledger: every field, what mutates it, when |
| `diagnose-a-stale-schema-cache.md` | how-to | Operationally the most useful thing you will write |
