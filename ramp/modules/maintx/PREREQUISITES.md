# PREREQUISITES — maintx (phase 6)

Unaided, before phase 6 opens. This module is small and its subject is security, so
the gate is about understanding rather than volume.

---

## Working prerequisites

- [ ] **Phase 5 green.** SQL-text parity across `phase-5/`; the fragment ledger is
      complete; `escaping-is-the-security-boundary.md` is written.
- [ ] Phase 5's `pre_query.py` produces `tx_vars` for every request — this phase
      executes it.
- [ ] Phase 2's routine metadata records volatility — this phase branches on it.
- [ ] `probe run --all` green for phases 0–5.

## Transactions and isolation

- [ ] You can explain what a transaction guarantees, and what `ROLLBACK` undoes.
      → [level 5](../../READING.md#level-5--transactions-roles-and-row-level-security)
- [ ] You can name the four SQL isolation levels and say what anomaly each permits.
      → level 5, PostgreSQL manual ch 13
- [ ] You can explain what Postgres's Repeatable Read actually guarantees, and how it
      differs from the standard's. → level 5
- [ ] You can explain what a read-only transaction forbids. → level 5

## Roles, GUCs, and the leak

- [ ] **You can explain what `SET LOCAL` does that `SET` does not, and describe the
      exact data leak a plain `SET` causes behind a connection pool.** This is the
      single most important box in this file. → level 5
- [ ] You can use `set_config` and `current_setting`, including the `missing_ok`
      argument. → level 5
- [ ] You can explain `SET ROLE` and what privileges it changes. → level 5
- [ ] You can explain GUC scoping: session, transaction, function. → level 5

## Row-level security

- [ ] You can write an RLS policy from scratch, enable it on a table, and explain who
      it applies to and who bypasses it. → level 5, PostgreSQL manual §5.9
- [ ] You can explain the difference between `USING` and `WITH CHECK`. → level 5
- [ ] You can explain how a policy reads a request-scoped value, and why that requires
      the value to be set inside the same transaction. → level 5
- [ ] You can explain why a table owner or superuser may not see policies apply, and
      how to test as an unprivileged role. → level 5

## Connection pooling

- [ ] You can explain what a pool reuses and what therefore must be reset between
      uses. → level 0, `asyncpg` docs
- [ ] You can explain the difference between an acquisition timeout and a query
      timeout, and why they should produce different HTTP responses.

## Reading Haskell

- [ ] You can read `hasql` session and transaction code well enough to see what runs
      inside the transaction and in what order.
      → [level 1](../../READING.md#level-1--reading-haskell) + `hasql` docs
- [ ] You can read result-decoder code and say what shape the decoded value has.
      → level 1

## Concepts specific to this module

- [ ] You can explain why the transaction, rather than the request, is the unit of
      isolation here.
- [ ] You can explain what `Prefer: tx=rollback` is *for* — who wants a request whose
      effects are undone.
- [ ] You can explain why the error detail exposed differs for authenticated versus
      anonymous requests, and what that is protecting.

## Scaffold docs you must have read

- [ ] `docs/query/reference/generated-sql.md` — you are about to execute this.
- [ ] `docs/query/explanation/escaping-is-the-security-boundary.md` — this phase is the
      other half of the security story.
- [ ] `docs/schemacache/reference/cache-contents.md` — volatility lives there.

---

## If several boxes are unchecked

The `SET LOCAL` box is the one to be rigid about, and the fastest way to close it is
not reading — it is the experiment in [`HOWTO.md`](HOWTO.md) §1: use `SET`, commit,
and watch the value survive on the connection. Ten minutes, and it makes the rest of
the phase obvious.
