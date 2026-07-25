# pipeline — the shape of the whole system

**Covers:** [`src/PostgREST/App.hs`](../../../src/PostgREST/App.hs) (337 LOC), plus
the *type signatures* of every stage it composes
**Phase:** 1

The map before the territory. `App.hs` is the composition root: it is where every
other module meets, and it is short. One careful pass through it buys you a frame
that every later phase hangs on.

You are not studying implementations here. You are learning **what each stage is,
what type crosses each boundary, and which stage rejects what**.

---

## The pipeline

```
  Wai.Application  ─────────────────────────────────  App.hs:147  postgrest
        │
        ├─ Auth.getAuthResult ──────────────▶ AuthResult{role, claims}
        │
        ├─ ApiRequest.userApiRequest ───────▶ ApiRequest       ← reject 1: parse
        │
        ├─ Plan.actionPlan ─────────────────▶ ActionPlan       ← reject 2: schema
        │     (reads SchemaCache)                 = Db DbActionPlan
        │                                         | NoDb InfoPlan
        ├─ Query.mainQuery ─────────────────▶ MainQuery{Snippet}
        │
        ├─ MainTx.mainTx ───────────────────▶ DbResult         ← reject 3: db/tx
        │
        ├─ Response.actionResponse ─────────▶ PgrstResponse
        │
        └─ toWaiResponse ───────────────────▶ Wai.Response
```

Three rejection points, each answering without touching the database — except the
third, which is *in* the database. **Which** point rejects a request is part of
the contract: a parse rejection and a planning rejection carry different PGRST
code families and mean different things to a client.

---

## What's in the file

| Region | What it does | Why you care |
|---|---|---|
| `run` (`App.hs:82`) | process entry: sockets, signal handlers, admin server, the main loop | The lifecycle you will study properly in Phase 10 |
| `postgrest` (`App.hs:147`) | **the pipeline itself** — the function this whole module is about | Read this one closely |
| `serverSettings` (`App.hs:140`) | Warp configuration | Skim |
| `withTiming` (`App.hs:272`) | `Server-Timing` instrumentation | Explains `TimeIt.hs`'s existence |
| `traceHeaderMiddleware` (`App.hs:281`) | request tracing header | Skim |
| `addRetryHint` / `isServiceUnavailable` (`App.hs:291`) | 503 + `Retry-After` | The pool-recovery contract; Phase 10 |
| `initSocket` / `initServerSocket` / `initAdminServerSocket` (`App.hs:299`) | TCP and unix sockets | Phase 10 |
| `checkMainAppLive` (`App.hs:320`) | admin liveness | Phase 11 |

Roughly half the file is lifecycle, not request handling. That split is itself
worth noticing: PostgREST is a long-running process with reloadable state, and
the request path is the smaller half of the problem.

---

## Key concepts

**`ActionPlan` is a sum type, and the split matters.**
`Db DbActionPlan | NoDb InfoPlan` ([`Plan.hs:131`](../../../src/PostgREST/Plan.hs)).
Some requests — `OPTIONS`, the OpenAPI root — never need the database at all.
Noticing this early explains several later behaviours that otherwise look
arbitrary.

**Auth runs first, before parsing.** A bad token is rejected before the query
string is even looked at. Predict what that means for the error you get when you
send *both* a bad token and a malformed query string; it is a good first
falsifiable prediction.

**The whole request is one transaction.** Not visible in `App.hs`, but it is the
consequence of `mainTx` being a single stage. Phase 6 is about what that buys and
what it costs.

**Types are the documentation.** `actionPlan :: Action -> AppConfig -> ApiRequest
-> SchemaCache -> Either Error ActionPlan` ([`Plan.hs:167`](../../../src/PostgREST/Plan.hs))
tells you the planner is pure, takes the schema cache as an argument, and cannot
do I/O. That is three real facts from one line, before reading any body.

---

## Traps

- **Do not follow every call.** The temptation in Phase 1 is to descend into
  `Plan.hs` the moment you see `actionPlan`. Don't. Read signatures, not bodies.
  Descending here is how Phase 1 turns into an unstructured month.
- **Middleware ordering is invisible in the type.** Several behaviours (CORS,
  tracing, timing) are composed as Wai middleware and do not appear in the
  pipeline sketch above. Find them, and note which run before auth.
- **`Auth.hs` is 34 lines.** The name suggests substance; the substance is in
  `Auth/Jwt.hs` and `Auth/JwtCache.hs`. Do not conclude auth is trivial.
- **Haskell's laziness means the reading order is not the execution order.** A
  value bound early may be forced late or never. It rarely matters for
  understanding PostgREST, but it will confuse you once — usually around error
  short-circuiting.

---

## Docs

[`../../docs/pipeline/`](../../docs/pipeline/) — Diátaxis tree for this module.
