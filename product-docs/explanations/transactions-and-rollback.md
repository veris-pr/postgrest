# Explain: Transactions & rollback

**Why this exists:** each request is one transaction with a per-request role.
Understanding the lifecycle, the GUC order, and the rollback knobs explains
atomicity, RLS correctness, and the dry-run `Prefer: tx=rollback`.

## One request, one transaction

- `GET`/`HEAD` → read-only transaction.
- `POST`/`PATCH`/`PUT`/`DELETE` → read-write transaction, commits on success.

The transaction holds the per-request role (`SET LOCAL ROLE`), the JWT claims
as GUCs (`request.jwt.claims` + per-claim `request.jwt.claim.*`), the
`search_path`, role settings, and any hoisted function settings. All as
`SET LOCAL` — they vanish when the transaction ends, so requests don't leak
state into each other.

## The GUC application order matters

PostgREST applies settings in a fixed order (mirroring the Haskell source):

```
searchPath  →  roleSettings  →  role  →  claims  →  method/path
           →  headers  →  cookies  →  timezone  →  funcSettings  →  appSettings
```

Why order matters:

- `role` before `claims`: claims GUCs are set *as* the impersonated role.
- `roleSettings` before `role`: role-specific settings apply to the role
  you're about to become.
- `funcSettings` (hoisted, function-level) are applied at the transaction
  level so they affect the count query and media-handler transforms, not just
  the function call.

Get this order wrong and RLS / role-settings tests fail in subtle ways.

## `SET LOCAL ROLE`

The single security-critical line. The authenticator connection switches to
the user role for this transaction only. After commit/rollback, the
connection returns to the authenticator for the next request. `noinherit` on
the authenticator ensures it doesn't keep user rights between requests.

## Commit / rollback

- **Success** → commit. Mutations persist; reads were read-only anyway.
- **Any Postgres error** → rollback + map SQLSTATE to an HTTP status.
- **`Prefer: tx=rollback`** → run the work, then roll back. The response still
  shows what *would* have happened (with `return=representation`). Requires
  `PGRST_DB_TX_END=commit-allow-override`.

## `tx_end` modes

`PGRST_DB_TX_END` controls the default transaction end:

- `commit` (default) — mutations commit.
- `commit-allow-override` — commit, but honour `Prefer: tx=rollback` to
  roll back (needed for the dry-run preference and for differential tests).
- `rollback` — always roll back (testing only).

## Isolation

Read-only transactions use the isolation level configured for the role
(`role_settings` can set `default_transaction_isolation`). Read-write uses the
configured write isolation. PostgREST does not pick per-request isolation.

## Atomicity of the response

The HTTP response is built *from the result row* of the SQL PostgREST
generated — the same statement that did the work also returns the body,
`Content-Range` totals, and the GUC overrides (`response.headers` /
`response.status`). So the response and the DB state change atomically: if
the transaction rolls back, you get an error response, never a "success" with
no data committed.

## What this means for you

- A mutation either fully commits or fully rolls back — no partial writes
  across a single request.
- A batch `POST` (array body) is one statement (`json_to_recordset`); all rows
  commit together or none do.
- `Prefer: tx=rollback` is the safe way to preview a mutation before running
  it for real.
- Don't expect server-side state between requests: every request re-applies
  role + claims from scratch.

## Cross-references

- [Architecture & request pipeline](architecture-and-request-pipeline.md)
- [Authentication & RLS](authentication-and-rls.md) — the role + claims GUCs.
- [How-to: control output with Prefer](../how-tos/control-output-with-prefer.md) —
  `tx=rollback`, `max-affected`.