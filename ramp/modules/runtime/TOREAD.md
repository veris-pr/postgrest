# TOREAD — runtime (phase 10)

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. Guess the reload delay from what you know; measuring it is the milestone.

## Before the concurrency translation — the core reading

**Curriculum:** [level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you)

| Read | For |
|---|---|
| Marlow, *Parallel and Concurrent Programming in Haskell* ch 7–8 | `MVar`, and what it guarantees |
| Marlow ch 9–10 | STM, and what it gives beyond locks |
| Python `asyncio` — **Synchronization Primitives** | re-read now that you have real state to protect |
| PostgreSQL manual — `LISTEN` / `NOTIFY` | including what happens to pending notifications when a connection drops |
| `asyncpg` docs — connection listeners, pool internals | the port's mechanism |

Read Marlow **for the guarantees, not to write Haskell concurrency.** The point is to know
precisely what `atomicWriteIORef` and `TMVar` promise, so that choosing not to reproduce
them is a decision rather than an omission.

**Project docs, read critically:**

- [`docs/references/listener.rst`](../../../docs/references/listener.rst)
- [`docs/references/connection_pool.rst`](../../../docs/references/connection_pool.rst)
- [`docs/references/admin_server.rst`](../../../docs/references/admin_server.rst) — the
  endpoint contract, and the liveness/readiness distinction in upstream's own words
- [`docs/references/schema_cache.rst`](../../../docs/references/schema_cache.rst) — the
  reloading section specifically

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`TimeIt.hs`](../../../src/PostgREST/TimeIt.hs) | tiny | done in a minute |
| 2 | [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) | ~25 | **read twice.** A worker plus an `MVar` flag; the comment on `makeDebouncer` states the whole reload story |
| 3 | [`Client.hs`](../../../src/PostgREST/Client.hs) | small | backs `--ready` |
| 4 | [`AppState.hs`](../../../src/PostgREST/AppState.hs) | 432 | **every piece of shared state and its synchronization.** Make the list as you read — it becomes `reference/app-state.md` |
| 5 | [`Listener.hs`](../../../src/PostgREST/Listener.hs) | 118 | LISTEN, backoff, the two notification kinds |
| 6 | [`Admin.hs`](../../../src/PostgREST/Admin.hs) | small | the endpoints |
| 7 | [`App.hs`](../../../src/PostgREST/App.hs) — `run`, and `checkMainAppLive` | ~80 | **re-read from phase 1.** Startup ordering, `bracket` cleanup, and how liveness is actually determined |
| 8 | [`Unix.hs`](../../../src/PostgREST/Unix.hs) | ~50 | signal handler bodies, which phase 1 left as plumbing |

Step 4 has one task: **build the state table.** For each piece — what it is, who writes it,
what upstream uses to protect it, and whether the port needs a lock. That table is the
phase's design document and it must exist before `app_state.py` does.

Step 7 is a re-read with new eyes. In phase 1 the startup sequence was something to
reproduce; now it is something you understand the reasons for.

## Upstream tests, as specification

- [`test/io/test_io.py`](../../../test/io/test_io.py) — the reload tests; **runs against
  your port unchanged**
- [`test/io/postgrest.py`](../../../test/io/postgrest.py) —
  `sleep_until_postgrest_scache_reload()` and friends encode upstream's expected reload
  timings (0.2–0.3s). **These are a parity signal, not test helpers to ignore**
- [`test/io/test_replica.py`](../../../test/io/test_replica.py) — replica behaviour
- [`test/spec/Feature/ConcurrentSpec.hs`](../../../test/spec/Feature/ConcurrentSpec.hs) —
  concurrent requests during state change
- [`test/observability/Observation/SchemaCacheSpec.hs`](../../../test/observability/Observation/SchemaCacheSpec.hs)
  — skim; the observations are phase 11 but the *events* are here

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before the admin server

**Upstream history, and this one is worth the detour:** this checkout contains a recent
commit fixing the admin server dying silently
(`git log --oneline --all -- src/PostgREST/Admin.hs`). Read that commit and its diff. It is
a small, real example of how this project finds and fixes an operational bug, and it tells
you why the admin server must be supervised rather than merely started.

## Alongside — needed at phase 11

Read [`Observation.hs`](../../../src/PostgREST/Observation.hs) — all 38 constructors — now,
while building the things they describe. Many of them are events this phase produces, and
seeing the vocabulary while the state machinery is fresh makes phase 11 mostly wiring.

---

## Prerequisite scaffold docs

- [`docs/config/explanation/reloadable-versus-restart.md`](../../docs/config/README.md) —
  **required.** This phase implements it.
- [`docs/config/reference/options.md`](../../docs/config/README.md) — the reloadable column
  is the specification for what reload must change.
- [`docs/pipeline/explanation/config-is-re-read-per-request.md`](../../docs/pipeline/README.md)
  — the phase-1 re-read is what makes reload observable at all.
- [`docs/schemacache/explanation/what-the-server-must-know.md`](../../docs/schemacache/README.md)
  — you wrote about staleness there; this phase fixes it.

---

## Docs you will write

Phase 10 is open until all seven are off `planned` in
[`../../docs/runtime/README.md`](../../docs/runtime/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `state-that-changes-under-you.md` | explanation | What must be atomic versus eventually right. **The STM-to-event-loop translation, per piece of state, with reasons.** `In PostgREST`. |
| `reload-without-restart.md` | explanation | **Diagram mandatory.** `NOTIFY` → queryable table, including the debounce and the measured timing. |
| `readiness-versus-liveness.md` | explanation | Two questions, two endpoints, and what conflating them breaks. |
| `app-state.md` | reference | **Scope ledger:** every piece of state, its type, who writes it, upstream's protection, the port's lock decision. |
| `admin-endpoints.md` | reference | **Scope ledger:** every endpoint, its responses, port status. |
| `reload-the-schema-cache.md` | how-to | Three ways, with measured timings. |
| `add-a-table-without-restarting.md` | tutorial | **Last.** Clean checkout. |

`state-that-changes-under-you.md` is the one that matters most: it is where the project's
central "concept over mechanism" decision gets its fullest justification, and a future
reader deciding whether to add a lock will consult it.
