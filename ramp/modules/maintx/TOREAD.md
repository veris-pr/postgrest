# TOREAD — maintx (phase 6)

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing.

## Before the psql experiments — the core reading of this phase

**Curriculum:** [level 5](../../READING.md#level-5--transactions-roles-and-row-level-security)

| Read | For |
|---|---|
| PostgreSQL manual — **Concurrency Control**, ch 13 | isolation levels, and what Repeatable Read actually guarantees |
| PostgreSQL manual — **Row Security Policies**, §5.9 | RLS: `USING` vs `WITH CHECK`, who bypasses policies |
| PostgreSQL manual — `SET` / `SET LOCAL`, `set_config`, `current_setting` | **the heart of this phase.** Read the scoping rules carefully |
| PostgreSQL manual — **Database Roles** and `SET ROLE` | what changes when the role changes |

Do the experiments in [`HOWTO.md`](HOWTO.md) §1–§2 **while** reading these, not after.
The `SET` versus `SET LOCAL` leak is a paragraph in the manual and a visceral fact in
`psql`, and only the second one sticks.

**Project docs, read critically:**

- [`docs/references/transactions.rst`](../../../docs/references/transactions.rst) —
  upstream's own account. Check it against `MainTx.hs`.
- [`docs/explanations/db_authz.rst`](../../../docs/explanations/db_authz.rst) — the
  authorization model this phase implements.
- [`docs/explanations/schema_isolation.rst`](../../../docs/explanations/schema_isolation.rst)
  — why `search_path` matters here.

Disagreements between these and the source are doc bugs and are among the easiest
legitimate contributions available ([`../../PLAN.md`](../../PLAN.md) §7).

## Before writing the pool

**Curriculum:** `asyncpg` docs — pools, acquisition timeouts, and transaction
management. Note where `asyncpg`'s transaction API differs from issuing `BEGIN`
yourself, and pick deliberately: you need control over isolation and read-only mode.

**Upstream source:** `hasql-pool` docs on Hackage, briefly, for what upstream's pool
guarantees — the port does not need to match its internals, only its observable
behaviour.

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs) | small | re-read from phase 5, now as statements that get *executed* |
| 2 | [`MainTx.hs`](../../../src/PostgREST/MainTx.hs) | 273 | the whole module. The statement ordering is the security model |
| 3 | [`App.hs:221–236`](../../../src/PostgREST/App.hs) | 15 | how `MainTx.mainTx` is consumed, the `NoDbTx`/`DbTx` branch, and the anonymous-role flag on `PgError` |
| 4 | [`AppState.hs`](../../../src/PostgREST/AppState.hs) — `usePool` only | small | just enough for the pool; the rest is phase 10 |

**Where to stop.** Do not read `AppState.hs` fully, and do not follow `DbResult` into
`Response.hs` — that is phase 7.

## Upstream tests, as specification

- [`test/spec/Feature/RollbackSpec.hs`](../../../test/spec/Feature/RollbackSpec.hs) —
  `Prefer: tx=rollback`, the clearest statement of what it must do
- [`test/spec/Feature/RpcPreRequestGucsSpec.hs`](../../../test/spec/Feature/RpcPreRequestGucsSpec.hs)
  — GUCs and the pre-request function
- [`test/spec/Feature/ConcurrentSpec.hs`](../../../test/spec/Feature/ConcurrentSpec.hs)
  — concurrent requests, which is where a `SET` leak would show
- [`test/spec/Feature/NoSuperuserSpec.hs`](../../../test/spec/Feature/NoSuperuserSpec.hs)
  — running without superuser, i.e. with RLS actually applying
- [`test/spec/Feature/ExtraSearchPathSpec.hs`](../../../test/spec/Feature/ExtraSearchPathSpec.hs)
  — `search_path` behaviour

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before error mapping

**Curriculum:** PostgreSQL manual — **Error Codes** (SQLSTATE). You need the classes,
not the list. Phase 7 does the full mapping to HTTP status; here you need enough to
construct `PgError` correctly.

## Alongside — needed at phase 7

[level 6](../../READING.md#level-6--http-as-a-contract) — RFC 9110 §15 (status codes)
and the `Content-Range` sections. Phase 7's gate is predicting status and headers for
20 edge cases, and that is much easier if the RFC is already familiar.

---

## Prerequisite scaffold docs

- [`docs/query/reference/generated-sql.md`](../../docs/query/README.md) — you are
  executing exactly this.
- [`docs/query/explanation/escaping-is-the-security-boundary.md`](../../docs/query/README.md)
  — this phase is the other half of the security story: escaping stops injection,
  `SET LOCAL` plus RLS stops unauthorized reads.
- [`docs/schemacache/reference/cache-contents.md`](../../docs/schemacache/README.md) —
  volatility, which decides read-only mode.

---

## Docs you will write

Phase 6 is open until all six are off `planned` in
[`../../docs/maintx/README.md`](../../docs/maintx/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `one-transaction-per-request.md` | explanation | The statement sequence, why the order is the security model. `In PostgREST`. |
| `how-rls-sees-the-request.md` | explanation | **Diagram mandatory.** Bearer token → role → GUC → policy expression, every step named. |
| `transaction-variables.md` | reference | **Scope ledger:** every GUC, its source, its visibility to SQL, port status. |
| `isolation-and-rollback.md` | reference | Levels, read-only mode, `Prefer: tx=rollback`. |
| `write-a-policy-that-reads-claims.md` | how-to | Written from the §2 experiment, including breaking it. |
| `watch-a-transaction.md` | tutorial | **Last.** Follow one request in the Postgres log, statement by statement. |

`how-rls-sees-the-request.md` is the one to write most carefully — phase 8 requires it,
and it is the document that explains why any of this is safe.
