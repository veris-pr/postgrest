# runtime — staying alive and staying current

**Covers:** [`AppState.hs`](../../../src/PostgREST/AppState.hs) (432) ·
[`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) (218) ·
[`Listener.hs`](../../../src/PostgREST/Listener.hs) (118) ·
[`Client.hs`](../../../src/PostgREST/Client.hs) (100) ·
[`Network.hs`](../../../src/PostgREST/Network.hs) (61) ·
[`Unix.hs`](../../../src/PostgREST/Unix.hs) (53) ·
[`Cors.hs`](../../../src/PostgREST/Cors.hs) (50) ·
[`Version.hs`](../../../src/PostgREST/Version.hs) (41) ·
[`TimeIt.hs`](../../../src/PostgREST/TimeIt.hs) (20) ·
[`Debounce.hs`](../../../src/PostgREST/Debounce.hs) (19) — 1,112 LOC
**Phase:** 10

Everything that makes PostgREST a long-running *process* rather than a request
function. Mutable shared state, reloading without downtime, connection recovery,
sockets, and signals.

Phases 1–9 studied a pure pipeline. This is the impure shell around it, and it is
where the design decisions are about *time*.

---

## The state

[`AppState.hs:75`](../../../src/PostgREST/AppState.hs) — a small record, and
every field is there because something must change while the process runs:

```haskell
data AppState = AppState
  { statePool             :: SQL.Pool
  , statePgVersion        :: IORef PgVersion
  , stateSchemaCache      :: IORef (Maybe SchemaCache)   -- Maybe: may not be loaded yet
  , stateSCacheStatus     :: SchemaCacheStatus
  , stateIsListenerOn     :: IORef Bool
  , debouncedSCacheLoader :: IO ()
  , stateConf             :: IORef AppConfig
  , stateGetTime          :: IO UTCTime                  -- injected, not called directly
  , … }
```

Two details worth pausing on. `stateSchemaCache` is `IORef (Maybe SchemaCache)` —
the `Maybe` encodes "not loaded yet", which is why `/ready` can be false while
the process is up. And `stateGetTime` is an *injected* action rather than a
direct clock call — a small, deliberate testability seam.

The `IORef`s hold whole values that are **replaced, never mutated in place**. A
reload builds a new schema cache and swaps the reference; in-flight requests keep
the old one. That is the entire concurrency story for reloads, and it is much
simpler than it could have been.

---

## Reload, end to end

```
  NOTIFY pgrst, 'reload schema'          (or SIGUSR1 / SIGUSR2)
        │
  Listener.hs        dedicated LISTEN connection, exponential backoff on failure
        │
  Debounce.hs        makeDebouncer — collapses a burst into one run
        │
  AppState.schemaCacheLoader
        │
  querySchemaCache → new SchemaCache → atomically swap the IORef
        │
  stateSCacheStatus / isLoaded / isPending → /ready
```

[`Debounce.hs`](../../../src/PostgREST/Debounce.hs) is 19 lines and worth reading
in full: an `MVar` used as a one-slot mailbox, so a burst of a hundred
notifications produces one reload. It is a small, complete idea.

---

## Key concepts

**The listener is a separate connection.** `LISTEN` occupies a connection, so it
cannot come from the request pool. It has its own lifecycle, its own failures,
and its own backoff — and `stateIsListenerOn` exposes whether it is healthy,
because a server that cannot hear reload notifications is degraded even though
requests still work.

**`Cache/Sieve.hs` is a cache *algorithm*.** A generic mutable cache implementing
the SIEVE eviction policy, in STM. It is infrastructure used by other caches, not
an HTTP caching feature — do not let the module name mislead you.

**`Client.hs` exists for `postgrest ready`.** The CLI subcommand queries the
admin server over HTTP, which is why a server binary ships an HTTP *client*.

**Signals are a configuration interface.** `Unix.hs` — `SIGUSR1`/`SIGUSR2` for
reloads, `SIGTERM`/`SIGINT` for graceful shutdown. Signals and `NOTIFY` are two
paths to the same operations.

**CORS is 50 lines and answered before auth.** A preflight needs no token; find
where it sits relative to authentication in the middleware order.

---

## Traps

- **Assuming reload is atomic across everything.** Config and schema cache reload
  separately, and ordering between them matters. Predict it.
- **Missing the `Maybe` in `stateSchemaCache`.** "Not loaded" is a real state with
  real behaviour, distinct from "loaded and empty".
- **Assuming `NOTIFY` is reliable.** It is not delivered to a disconnected
  listener. What happens to a notification sent while the listener is
  reconnecting is a real operational question — probe it.
- **Reading `Cache/Sieve.hs` expecting HTTP caching.** It is an eviction
  algorithm, in STM, with GADTs. Dense and self-contained.
- **Skipping `TimeIt.hs` and `Debounce.hs` for being tiny.** 39 lines together and
  both are complete, readable ideas.
- **Assuming pool recovery is automatic and invisible.** It has an observable
  state machine, and 503 with `Retry-After` is part of the contract.

---

## Docs

[`../../docs/runtime/`](../../docs/runtime/)
