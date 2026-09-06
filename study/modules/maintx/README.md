# maintx — one transaction per request

**Covers:** [`MainTx.hs`](../../../src/PostgREST/MainTx.hs) (273 LOC)
**Phase:** 6

Small module, large consequences. Every HTTP request is exactly one PostgreSQL
transaction, and this is where that happens: pick the mode and isolation level,
set the role, set the request GUCs, run the statement, decode the result, check
the failure conditions, and possibly roll back.

This is rejection point 3 — and unlike the other two, it is *inside* the
database. It is also where PostgREST's authorization model finally becomes
concrete: the server does not decide who may see what. PostgreSQL does, because
the transaction runs as the right role with the right GUCs set.

---

## The shape

```
  mainTx  (:91)
    ├── planTxMode      (:106)  read-only or read-write?
    ├── planIsoLvl      (:110)  from config, per-role, per-function
    │
    │   BEGIN
    ├──── SET LOCAL role
    ├──── SET LOCAL request.jwt.claims / request.headers / …   ← RLS reads these
    ├──── role settings from pg_db_role_setting
    ├──── the pre-request hook, if configured
    │
    ├── actionResult    (:117)  run the statement, decode the result
    │     ├── failPut                    (:215)
    │     ├── failNotSingular            (:224)
    │     └── failExceedsMaxAffectedPref (:230)
    │
    ├── optionalRollback (:237)  Prefer: tx=rollback
    │   COMMIT  (or ROLLBACK)
```

The GUC ordering in the middle block is load-bearing. Get it wrong and RLS
policies see the wrong claims, or role settings override request settings, or
vice versa. Working out *why* the order is what it is is the core exercise here.

---

## Key concepts

**`SET LOCAL role`, not a per-user connection.** PostgREST connects as one
authenticator role and switches to the request's role inside the transaction.
`SET LOCAL` means the switch is scoped to the transaction and cannot leak into
the next request on the same pooled connection. That single decision is what
makes connection pooling compatible with per-user authorization.

**GUCs are how the database sees the request.** `request.jwt.claims`,
`request.headers`, `request.cookies` are set as transaction-local settings, and
RLS policies and functions read them with `current_setting()`. **This is the
entire bridge between HTTP and PostgreSQL's authorization model** — the most
important idea in the module.

**Isolation is configurable at three levels** (`planIsoLvl`, `:110`): global
config, per-role settings, and per-function settings hoisted from the routine.
Precedence between them is worth predicting before reading.

**Failure conditions are post-hoc checks.** `failPut`, `failNotSingular`,
`failExceedsMaxAffectedPref` run *after* the statement and abort the transaction.
`Prefer: max-affected` is a genuine safety feature — a client can refuse a
`DELETE` that would remove more rows than expected — and it only works because
the whole request is one transaction.

**`Prefer: tx=rollback` makes the API safely explorable.** Also the reason your
probe corpus can contain mutations without polluting the fixture database.

---

## Traps

- **Assuming the role is set by connecting.** It is not. Find the `SET LOCAL`
  and confirm.
- **Assuming GUC order does not matter.** It does. Deliberately breaking the
  order in a probe is the best way to learn why.
- **Missing the read-only optimization.** `planTxMode` (`:106`) can mark a
  transaction read-only, which lets PostgreSQL do less work — and means a
  function marked `VOLATILE` cannot be called through a `GET`. This connects
  directly to `FuncVolatility` from Phase 2 and `InvokeMethod` from Phase 3.
- **Thinking authorization lives in PostgREST.** It does not. If you are looking
  for permission checks in the Haskell, you are looking in the wrong system —
  that is the design, not a gap.
- **Skimming the decoders** (`planRow` `:249`, `standardRow` `:261`). How the
  result set is decoded determines what `Content-Range` can say, which is a Phase
  7 dependency.
- **Assuming errors from PostgreSQL pass through unchanged.** `PgError`
  ([`Error/Types.hs:123`](../../../src/PostgREST/Error/Types.hs)) carries an
  `Authenticated` flag — the *same* database error is rendered differently
  depending on whether the request was authenticated, to avoid leaking schema
  information to anonymous callers. A small detail with real security intent.

---

## Docs

[`../../docs/maintx/`](../../docs/maintx/)
