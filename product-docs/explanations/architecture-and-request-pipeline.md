# Explain: Architecture & request pipeline

**Why this exists:** to give you a mental model of what happens to one HTTP
request, so the rest of the docs make sense. This is *understanding*, not
steps — see [Tutorial: Serve your first API](../tutorials/01-serve-your-first-api.md)
for steps.

## The one-sentence version

PostgREST is a stateless HTTP front-end that turns a request into parameterised
SQL against an already-introspected schema, runs it in a short transaction
under a per-request Postgres role, and shapes the result as JSON.

## The pipeline

Every request to the main socket flows through six stages. Every other
component exists to feed these stages or keep their shared state current.

```
HTTP request
   │
1. Auth        verify JWT (if any) → role + claims
2. ApiRequest  parse path, query DSL, headers, body → typed request record
3. Plan        resolve request against schema cache → AST (read/mutate/call)
4. Query       turn AST into SQL + params (+ role to impersonate)
5. MainTx      run SQL in a transaction; set role/claims GUCs; decode result
6. Response    shape result → status/headers/body JSON
   │
   ▼  HTTP response
```

Three **rejection points** can abort before or during the DB call:

1. **ApiRequest** — bad query string, unknown media type, bad range, bad
   method → `400` (PGRST1XX).
2. **Plan** — unknown table, no FK relationship for an embed, unknown RPC →
   `404` (PGRST2XX).
3. **MainTx** — any Postgres error → mapped by SQLSTATE to an HTTP status
   (`23505`→`409`, `42501`→`403/401`, `08*`→`503`, …).

Anything not rejected becomes a JSON response with status-coded headers.

## Why these stages are separate

Each stage is a *pure function* of its inputs (modulo the DB I/O in MainTx).
That separation buys three things:

- **Testability.** Parsing, planning, and SQL generation can be unit-tested
  with no database. Only MainTx needs a live Postgres.
- **Rejection before cost.** A request for a nonexistent table never touches
  the pool. Parse/plan failures are cheap and synchronous-ish.
- **Diff debugging.** Because each stage mirrors a Haskell source module
  (`ApiRequest.hs`, `Plan.hs`, …), when behaviour is wrong you can compare
  the Python stage's output to the Haskell reference stage-by-stage.

## Where state lives

The pipeline is stateless per request. The only shared mutable things it
reads are:

- **`AppState`** — the config record, the schema cache, the connection pool,
  the JWT cache, listener/health flags, metrics counters.
- **The pool** — asyncpg connections, reused across requests.

Both are read-only from the request path. Reload (config or schema) happens
on a separate background task driven by `LISTEN`/`NOTIFY` (or signals, or the
admin `/reload` endpoint). Reload swaps the live record in place; in-flight
requests keep using the old one until they finish.

## The schema cache is the routing table

There are **no static routes**. The path `/projects` resolves to a table only
because the schema cache knows `api.projects` exists and is exposed. The cache
also holds column types (for casting filter values) and foreign-key
relationships (for embedding). It is queried once at startup and on each
reload. Read [The schema cache](the-schema-cache.md) for how it's built.

## The role is the security model

PostgREST connects as one Postgres role (the *authenticator*) and, per
request, `SET LOCAL ROLE <user_role>` for the transaction. All access control
is Postgres `GRANT`/`REVOKE` and row-level security. PostgREST has no user
table, no permission table, no auth middleware of its own — see
[Authentication & RLS](authentication-and-rls.md).

## Transactions are short and per-request

Each request is one transaction: read-only for GET/HEAD, read-write for
mutations, with the role/claims/search-path/role-settings applied as `SET
LOCAL` GUCs at the start. `Prefer: tx=rollback` runs the work and rolls back
(dry-run). On success the transaction commits; on any error it rolls back and
the SQLSTATE is mapped to an HTTP status. See
[Transactions & rollback](transactions-and-rollback.md).

## Two sockets: main and admin

PostgREST serves **two** HTTP sockets from one process:

- **Main** (`PGRST_SERVER_PORT`, default 3000) — the public API.
- **Admin** (`PGRST_ADMIN_SERVER_PORT`) — `/liveness`, `/ready`, `/config`,
  `/reload`, `/schema-cache`, `/metrics` (Prometheus). Operational, not public.

Splitting them lets you expose the API publicly while keeping admin/health
on a private socket or unix socket.

## Why it's async

One event loop drives HTTP, the DB pool, and the LISTEN connection. Requests
don't block each other on the DB because asyncpg multiplexes pool connections
cooperatively. The only dedicated task is the LISTEN connection — it waits on
`NOTIFY` and triggers a debounced reload.

## What this design gives up

- **No session state.** Each request is self-contained; you can't rely on
  server-side session continuity (use JWTs).
- **No server-side joins you didn't model.** Embedding only follows foreign
  keys you defined. Arbitrary joins need a view or a function.
- **The schema cache is eventually consistent.** Changes need a reload
  (NOTIFY/signal/endpoint) to be visible. In-flight requests keep the old view.

## Cross-references

- [The schema cache](the-schema-cache.md) — how introspection works.
- [Resource embedding](resource-embedding.md) — how `select=rel(...)` becomes SQL.
- [Authentication & RLS](authentication-and-rls.md) — role impersonation.
- [The error model](the-error-model.md) — the rejection points in detail.
- [Reference: configuration](../reference/configuration.md) — every knob.