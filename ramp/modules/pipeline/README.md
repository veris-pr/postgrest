# pipeline

**Ports:** [`src/PostgREST/App.hs`](../../../src/PostgREST/App.hs) ·
[`main/Main.hs`](../../../main/Main.hs) ·
[`Cors.hs`](../../../src/PostgREST/Cors.hs) ·
[`Network.hs`](../../../src/PostgREST/Network.hs) ·
[`Unix.hs`](../../../src/PostgREST/Unix.hs)
**Phase:** 1
**Upstream commit ported against:** _(fill in when the phase opens)_

Docs: [`../../docs/pipeline/README.md`](../../docs/pipeline/README.md)

---

## What this module is

The composition root. `App.hs` is 337 lines and it is the most valuable file in
the project to read first, because `postgrestResponse` (line 186) lays the entire
server out as sequential statements in one function. There is no framework
indirection to chase: the seven stages are seven lines.

```
   HTTP request
        │
        ▼  traceHeaderMiddleware · Cors.middleware
   ┌────────────────────────────────────────────────────────┐
   │ 1  Auth.getAuthResult          → AuthResult            │  can reject: 401
   │ 2  ApiRequest.userPreferences  → Preferences           │
   │    ApiRequest.userApiRequest   → ApiRequest            │  can reject: 400
   │ 3  Plan.actionPlan             → ActionPlan            │  can reject: 400/300/406
   │ 4  Query.mainQuery             → MainQuery             │  (pure; cannot fail)
   │ 5  MainTx.mainTx               → DbResult              │  can reject: 4xx/5xx
   │ 6  Response.actionResponse     → PgrstResponse         │
   │ 7  toWaiResponse               → Wai.Response          │
   └────────────────────────────────────────────────────────┘
        │
        ▼  + Server-Timing, Vary, Retry-After, Warning
   HTTP response
```

**Three rejection points, and knowing which is which is the phase's real content:**

| Rejected at | Example | Touches the DB? |
|---|---|---|
| `ApiRequest` — parse | `?select=)))` | no |
| `Plan` — resolve against the schema cache | `GET /nonexistent_table` | no |
| `MainTx` — execution | RLS denies the row | yes |

A bad JWT is rejected before all three, at stage 1.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`app.py`](../../pyrest/app.py) | `App.hs` | The seven stages, present as functions from day one, raising `NotImplementedError` |
| [`cors.py`](../../pyrest/cors.py) | `Cors.hs` | Starlette middleware. Check upstream's allowed-header list rather than using Starlette's defaults |
| [`network.py`](../../pyrest/network.py) | `Network.hs` | Address resolution, hostname escaping, special hostnames (`*`, `*4`, `!4`, `*6`, `!6`) |
| [`unix.py`](../../pyrest/unix.py) | `Unix.hs` | Domain sockets, `SIGUSR1`/`SIGUSR2`/`SIGINT`/`SIGTERM`. Handlers land in phase 10; the socket work is here |
| [`__main__.py`](../../pyrest/__main__.py) | `Main.hs` | Line-buffer all three streams. Upstream does this deliberately — see its comment |

## Key concepts to carry over

**The config is re-read inside the handler, per request.** [`App.hs:152`](../../../src/PostgREST/App.hs)
has the comment: *the config must be read again because it can reload*. Closing
over config at startup is the obvious design and it is wrong — it makes runtime
config reload impossible. Port the re-read even though nothing reloads until
phase 9.

**The schema cache may be absent.** `getSchemaCache` returns a `Maybe`. Absent
means still loading, and it produces `PGRST002`, not a crash. The port must model
"not ready yet" as a first-class state from phase 1.

**The auth role is captured before the error path.** Upstream wraps the pipeline in
`runWriterT . handleError . runExceptT` and comments that the `tell` must come
before `runExceptT` *to make sure the role is not lost on error*. The role is
needed for logging even when the request fails. In Python: capture the role into a
mutable holder before the try/except, not inside it.

**Timings are conditional.** `withTiming` only measures when
`configServerTimingEnabled`. Do not measure unconditionally and discard.

**Retry-After is added on the way out.** Any 503 gets a `Retry-After` from
`AppState.getNextDelay`, applied after the response is built.

## Parity traps

- **`Vary` is only added if absent.** `varyHeaderPresent` checks first. Adding it
  unconditionally produces a duplicate header on some paths.
- **The body is read once, strictly**, before parsing
  ([`App.hs:208`](../../../src/PostgREST/App.hs)). Streaming it changes error
  behaviour on malformed input.
- **Middleware order:** `traceHeaderMiddleware` wraps `Cors.middleware` wraps the
  app. ASGI middleware nests in the opposite order to how it reads — get this
  wrong and the trace header is missing on preflight responses.
- **`connWorker` fires only when the cache is present.** On a 503 *with* a schema
  cache, upstream kicks the connection worker; with an empty cache it deliberately
  does not, to avoid duplicating the load (see the comment citing issue #3704).
- **The server header is `postgrest/<version>`,** set in `serverSettings`. uvicorn
  sends its own by default; override it.
- **`Warning` headers for legacy target names** are emitted only when
  `configUrlUseLegacyTargetNames` is on and the plan produced warnings. This is
  recent behaviour — check it against the source rather than this file.

## Deliberately deferred

| Thing | To |
|---|---|
| Config from files, env, database | phase 9 — phase 1 hardcodes, marked `TODO(phase 9)` |
| Signal handler bodies | phase 10 |
| The admin server | phase 10 |
| Real `AppState` (pool, caches, observer) | phases 6 and 10 |
| Every stage's body | its own phase |

Phase 1 delivers a server that boots, binds, negotiates CORS, and returns an
honest 501. That is the correct amount.
