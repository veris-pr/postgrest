# HOWTO — maintx

Phase 6. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

**Not delegable.** This is the security model.

---

## 0. Predict

1. Write the exact sequence of statements you believe runs inside one transaction for
   `GET /items?id=eq.1` with a valid JWT. In order.
2. What breaks if `SET` is used instead of `SET LOCAL`? Be specific about the failure.
3. How does an RLS policy read a JWT claim? Name the mechanism.
4. Does `Prefer: tx=rollback` still return the data?

Question 2 is the one to get right before writing any code.

## 1. Do it by hand in `psql` first

Before reading `MainTx.hs`. In a real database:

```sql
BEGIN;
  SET LOCAL role = 'some_role';
  SET LOCAL request.jwt.claims = '{"sub":"u1","role":"some_role"}';
  SELECT current_setting('request.jwt.claims', true);
  SELECT * FROM protected_table;   -- with an RLS policy reading the claim
ROLLBACK;
```

Then **break it deliberately**: use `SET` instead of `SET LOCAL`, commit, and observe
that the setting persists on the connection. That is the leak, and seeing it is worth
more than reading about it.

*Verify:* you can state exactly what a pooled connection would expose to the next
request.

## 2. Write the RLS policy that reads claims

Create a table, enable RLS, write a policy using
`current_setting('request.jwt.claims', true)::json ->> 'sub'`, and prove it filters.
Then break the policy on purpose and watch rows appear.

*This is the phase's real content.* Everything else is plumbing around it.

## 3. Read `MainTx.hs`

273 lines. Then re-read [`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs)'s
`txVarQuery` from phase 5, now as something that gets *executed* rather than built.

*Verify:* your §0 answer 1 against the real sequence; enumerate differences.

## 4. Minimal pool in `app_state.py`

Only enough to acquire a connection and run a transaction. Retry, backoff, and
observability are phase 10.

*Gotcha:* set the pool size and acquisition timeout from config, and make the
acquisition timeout error distinct from a query error — they produce different
responses.

## 5. The transaction, in order

Isolation and read-only mode → `SET LOCAL role` → GUCs → pre-request → main query.

*Verify:* `probe trace` shows your statement sequence beside the binary's. This is a
textual comparison and phase 5's `tx_vars` output should already match.

*Gotcha:* read-only mode depends on routine volatility from phase 2. A `VOLATILE`
function in a read-only transaction fails, and the error should match upstream's.

## 6. Result decoding

`DbResult` / `ResultSet`: row count (depending on `Prefer: count=`), the body, and the
GUC-set headers and status for phase 7.

*Verify:* counts match for `count=none`, `exact`, `planned`, `estimated`.

## 7. Rollback and isolation

`Prefer: tx=rollback`, and each configurable isolation level.

*Verify:* after a rollback the data is unchanged **and** the response contains it. A
test that only checks one of the two misses the point.

## 8. Error mapping

Postgres errors become `PgError`, with the anonymous-role flag affecting what detail
is exposed.

*Verify:* the same failing request as an authenticated and an anonymous user produces
upstream's two different bodies.

## 9. Documentation

- `explanation/one-transaction-per-request.md`
- `explanation/how-rls-sees-the-request.md` — **diagram mandatory**
- `reference/transaction-variables.md` — ledger of every GUC
- `reference/isolation-and-rollback.md`
- `how-to/write-a-policy-that-reads-claims.md` — write it from §2
- `tutorials/watch-a-transaction.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 6:

- every GUC upstream sets is in the ledger **and in the same order**
- `Prefer: tx=rollback` leaves no trace and still returns the data
- an RLS policy reading `request.jwt.claims` behaves identically against both servers
- isolation level config demonstrably takes effect

## Gotchas worth a day each

**`SET` versus `SET LOCAL` is a security bug, not a style choice.** With pooling, a
plain `SET` leaks the role and claims to whoever gets that connection next. Do the
§1 experiment; do not merely read this paragraph.

**Volatility debts from phase 2 come due here** and look like permission errors. If a
read-only transaction rejects something unexpectedly, check the routine's recorded
volatility before debugging the transaction.

**Claims are stubbed until phase 8.** Keep the stub obvious — a constant with a
`TODO(phase 8)` — so it cannot be mistaken for verification. A stub that looks like
working auth is exactly the wrong thing to forget about.

**Test the rollback both ways.** Data unchanged *and* response present. Checking only
the first passes trivially.
