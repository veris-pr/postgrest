# PREREQUISITES — runtime (phase 10)

Unaided, before phase 10 opens. This is the concurrency phase, and the gate is mostly
about knowing what upstream's tools guarantee so the translation is deliberate.

---

## Working prerequisites

- [ ] **Phase 9 green.** `--dump-config` matches for every fixture config; no
      `TODO(phase 9)` markers remain; the options ledger is exhaustive.
- [ ] **Phase 9's `reloadable-versus-restart.md` is written.** This phase implements the
      reload it describes, and the reloadable column of the options ledger must be right.
- [ ] Phase 6's minimal pool exists — this phase upgrades it.
- [ ] Phase 8's SIEVE cache exists — this phase wires it into `AppState`.
- [ ] `probe run --all` green for phases 0–9.

## Concurrency — the real gate

- [ ] You can explain what `atomicWriteIORef` guarantees and what it does **not**.
      → [level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you),
      Marlow ch 7–10
- [ ] You can explain what an `MVar` is and why
      [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) uses one as a flag rather than a
      queue. → level 8
- [ ] You can explain roughly what STM gives you that locks do not. → level 8
- [ ] **You can state the criterion for needing an `asyncio.Lock` on a single event
      loop** — that an invariant spans an `await` — and give one example where it applies
      and one where it does not. → level 0 + level 8
- [ ] You can explain why "add a lock everywhere to be safe" is worse than deciding per
      piece of state.
- [ ] You can explain what makes a state swap atomic from a reader's perspective, and why
      a half-built schema cache must never be visible.

## Postgres

- [ ] You can use `LISTEN` and `NOTIFY` in `psql`, in two sessions, and see the
      notification arrive.
      → [level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you)
- [ ] You can explain what happens to pending notifications when a listening connection
      drops. → level 8
- [ ] You can set up an `asyncpg` connection as a listener. → `asyncpg` docs

## Operations

- [ ] You can explain the difference between a **liveness** and a **readiness** probe, and
      what a load balancer or orchestrator does with each.
- [ ] You can describe what breaks when a service reports ready before it can serve
      traffic.
- [ ] You can explain exponential backoff and why a retry loop needs it.
- [ ] You can explain `Retry-After` and when a 503 should carry it.
      → [level 6](../../READING.md#level-6--http-as-a-contract)

## Unix

- [ ] You can install signal handlers in Python and say what is safe to do inside one.
      → level 0
- [ ] You can explain what a unix domain socket file left behind does to the next start.
- [ ] You can explain what "graceful shutdown" must actually do for a server holding two
      sockets and a database pool.

## Reading Haskell

- [ ] You can read `IORef`, `MVar`, and `TMVar` code and say what is guaranteed at each
      step. → level 1 + level 8
- [ ] You can read `bracket` and say what it guarantees on exception. → level 1 — upstream
      uses it for socket cleanup in [`App.hs`](../../../src/PostgREST/App.hs)
- [ ] You can read a `forever` worker loop with a delay and understand its termination
      conditions. → level 1

## Scaffold docs you must have read

- [ ] `docs/config/explanation/reloadable-versus-restart.md` — **required.** This phase
      implements it.
- [ ] `docs/config/reference/options.md` — the reloadable column is this phase's
      specification.
- [ ] `docs/pipeline/explanation/config-is-re-read-per-request.md` — the re-read you ported
      in phase 1 is what makes reload visible at all.
- [ ] `docs/schemacache/explanation/what-the-server-must-know.md` — you wrote about
      staleness there; this is the phase that fixes it.

---

## If several boxes are unchecked

The concurrency section is the gate, and the specific box to be strict about is the
`asyncio.Lock` criterion. This phase's central risk is not a bug — it is porting
upstream's mechanism instead of its concept, producing a lock-per-field `AppState` that is
slower, deadlock-prone, and obscures which invariants are real. That is a design mistake
made in the first hour and paid for throughout.
