# maintx

**Ports:** [`MainTx.hs`](../../../src/PostgREST/MainTx.hs) (273)
**Phase:** 6 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/maintx/README.md`](../../docs/maintx/README.md)

---

## What this module is

Stage 5: the only stage that touches the database. 273 lines — the smallest module of
any phase — and the one where PostgREST's security model becomes real rather than
theoretical.

**The transaction is the unit of a request.** Inside one transaction, in order:

```
   BEGIN [ISOLATION LEVEL …] [READ ONLY]
     SET LOCAL role = <role from the JWT>
     SET LOCAL request.jwt.claims = <the claims>
     SET LOCAL <other GUCs: method, path, headers, cookies, search_path…>
     [SELECT pre_request()]              ← if db-pre-request configured
     <the main query>                    ← RLS policies now see all of the above
   COMMIT  (or ROLLBACK if Prefer: tx=rollback)
```

The ordering is the security model. The role is set before the query, so the query
runs as that role; the claims are set before the query, so policies can read them.
Neither is optional and neither can move.

## `MainTx` has two shapes

```
   MainTx = NoDbTx DbResult      ← answered without a transaction (cached inspection)
          | DbTx    Session      ← a real transaction to run
```

[`App.hs:226`](../../../src/PostgREST/App.hs) branches on this, and `NoDbTx` is why
some requests never open a connection. Keep both.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`maintx.py`](../../pyrest/maintx.py) | `MainTx.hs` | The whole module. Also pushes `runtime/app_state.py`'s pool to a minimum working state |

## Key concepts to carry over

**`SET LOCAL`, not `SET`.** `SET LOCAL` is scoped to the transaction and reverts on
commit. With a connection pool, a plain `SET` leaks the role and the claims to the
next request that gets that connection — a cross-tenant data leak. Understand this
before writing the line.

**Volatility decides read-only.** A `STABLE` or `IMMUTABLE` routine can run in a
read-only transaction; `VOLATILE` cannot. This consumes phase 2's routine metadata,
and a wrong volatility there surfaces here as a confusing permission error.

**Isolation level is configurable**, per config and possibly per routine. Read which.

**`Prefer: tx=rollback` must leave no trace.** The work happens, the response is
built, then the transaction rolls back. Useful for testing against production, and it
must be genuinely complete — the response reflects work that was undone.

**Result decoding is part of parity.** `DbResult` and `ResultSet` carry the row count,
the body, and the GUC-set headers and status that phase 7 turns into HTTP. The count
depends on `Prefer: count=`.

**Errors from Postgres become `PgError`.** With a flag for whether the role is the
anonymous one ([`App.hs:230`](../../../src/PostgREST/App.hs) —
`Just authRole /= configDbAnonRole`), because the error detail exposed differs for
authenticated versus anonymous requests. That is an information-disclosure decision,
not a cosmetic one.

## Parity traps

- **GUC order matters** when one GUC's value depends on another, and it is compared
  textually against `pre_query.py`'s output from phase 5.
- **The pre-request function runs inside the transaction**, after the GUCs — so it can
  read them, and it can raise.
- **A failed transaction still logs a role.** Phase 1 captured the role before the
  error path for exactly this.
- **Connection acquisition timeout is distinct from query timeout**, and produces a
  different error and a `Retry-After`.
- **`SET LOCAL role` with a role that does not exist** produces a specific error
  upstream maps deliberately.
- **`search_path`** is set from `db-schemas` plus `db-extra-search-path`, and getting
  it wrong makes unqualified references in functions resolve differently.
- **Statement-level rollback versus transaction rollback** are different; read which
  upstream uses where.

## Deliberately deferred

| Thing | To |
|---|---|
| Turning `DbResult` into HTTP | phase 7 |
| The full pool (retry, backoff, observability) | phase 10 |
| `QueryObs` query logging | phase 11 |
| JWT verification producing the claims | phase 8 — until then, claims are stubbed |
