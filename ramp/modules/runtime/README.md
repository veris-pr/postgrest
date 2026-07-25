# runtime

**Ports:** [`AppState.hs`](../../../src/PostgREST/AppState.hs) (432) ·
[`Listener.hs`](../../../src/PostgREST/Listener.hs) (118) ·
[`Debounce.hs`](../../../src/PostgREST/Debounce.hs) (~25) ·
[`Admin.hs`](../../../src/PostgREST/Admin.hs) ·
[`Client.hs`](../../../src/PostgREST/Client.hs) ·
[`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) (ported in phase 8) ·
[`TimeIt.hs`](../../../src/PostgREST/TimeIt.hs)
**Phase:** 10 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/runtime/README.md`](../../docs/runtime/README.md)

---

## What this module is

The phase where the port stops being a request function and becomes a **server**: state
that changes while serving, a background listener, a second HTTP socket, and signals.

```
        ┌──────────────── AppState ────────────────┐
        │  pool · schema cache + status · config   │
        │  jwt cache · pg version · retry delay    │
        │  observer                                │
        └───▲───────────▲──────────────▲───────────┘
            │           │              │
     request path   Listener       signal handlers
     (reads)        (LISTEN/NOTIFY)  (SIGUSR1/SIGUSR2)
                        │              │
                        └──▶ debounce ─┘──▶ schemaCacheLoader
                                              │
        Admin server ──── /live /ready /config /schema-cache /metrics
```

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`timeit.py`](../../pyrest/runtime/timeit.py) | `TimeIt.hs` | Trivial. First |
| [`debounce.py`](../../pyrest/runtime/debounce.py) | `Debounce.hs` | ~25 lines and the whole reload story. Read it twice |
| [`app_state.py`](../../pyrest/runtime/app_state.py) | `AppState.hs` | Full version; phase 6 built the pool minimally |
| [`listener.py`](../../pyrest/runtime/listener.py) | `Listener.hs` | LISTEN/NOTIFY with exponential backoff |
| [`admin.py`](../../pyrest/runtime/admin.py) | `Admin.hs` | The second HTTP socket |
| [`client.py`](../../pyrest/runtime/client.py) | `Client.hs` | Backs `--ready`; phase 9 wired the command |
| [`sieve.py`](../../pyrest/runtime/sieve.py) | `Cache/Sieve.hs` | Already done in phase 8 — verify it against eviction observations here |

## Key concepts to carry over

**Debounce is the reload story.** [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) is
about 25 lines: a worker loop and an `MVar` used as a flag, so a burst of triggers causes
exactly one action run. Without it, ten `NOTIFY`s cause ten schema-cache reloads. The
comment on `makeDebouncer` says it plainly.

**The stated analog matters here more than anywhere.** Upstream uses `IORef`, `TMVar`, and
`stm-hamt`; the port uses one object on one event loop with `asyncio.Lock` only where an
invariant genuinely spans an `await`
([`../../PLAN.md`](../../PLAN.md) §2). Porting the anxiety rather than the design means
locks everywhere and deadlocks. Decide per piece of state, and write the decision down.

**Readiness and liveness are different questions.** `/live` asks "is the process
functioning" — [`checkMainAppLive`](../../../src/PostgREST/App.hs) checks the socket *and*
the main thread. `/ready` asks "can it serve traffic", which during a slow schema-cache
load is *no* while liveness is *yes*. Conflating them breaks deployments in a way that is
hard to diagnose, which is why they are two endpoints.

**The initial cache load happens before the main socket opens.**
[`App.hs:103–104`](../../../src/PostgREST/App.hs) — `schemaCacheLoader` then
`waitForSchemaCacheInit`, then the socket. So a listening server always has a cache, which
is what makes `PGRST002` a narrow case rather than the normal startup state.

**Connection retry with backoff, and `Retry-After`.** The pool retries; `getNextDelay`
feeds the hint phase 1 already attaches to 503s.

**Signals:** `SIGUSR1` reloads the schema cache, `SIGUSR2` reloads config, `SIGINT`/
`SIGTERM` shut down gracefully. Phase 1 built the plumbing; the bodies land here.

**The admin server can die silently.** Upstream has an observation for exactly that
(`AdminServerCrashedObs`), and a recent commit in this checkout fixed a silent-death bug.
Treat the admin server as something that must be supervised, not merely started.

## Parity traps

- **Reload timing is observable.** The milestone is predicting *how long* a `NOTIFY` takes
  to make a new table queryable — the debounce interval is part of the answer.
- **`sleep_until_postgrest_scache_reload()` in
  [`test/io/postgrest.py`](../../../test/io/postgrest.py)** encodes upstream's expected
  reload timings (0.2–0.3s). If the port is slower, those tests fail — and that is a real
  parity signal, not a flaky test.
- **The listener reconnects with exponential backoff** and its own observations.
- **A listener bug workaround exists** — `DBListenBugCallQueryFix` is an observation, so
  read why before assuming it is vestigial.
- **`/config` output** is `--dump-config`'s, over HTTP.
- **Admin endpoints have distinct status codes** during startup and failure.
- **Config reload does not reload everything** — only the reloadable set from phase 9.
- **Graceful shutdown must close both sockets** and remove unix socket files.

## Deliberately deferred

| Thing | To |
|---|---|
| All observations (`DBListen*`, `Pool*`, `SchemaCache*`) | phase 11 — the state is here, the reporting is there |
| Prometheus metrics on the admin socket | phase 11 |
| ETag / `Cache-Control` via `Cache/Sieve.hs` | out of scope unless upstream requires it; record the decision |
