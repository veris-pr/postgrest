# TODO — maintx

Phase 6. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same
commit.

**Not delegable** — the security model.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 5 green: SQL-text parity across `phase-5/`, fragment ledger complete,
      escaping doc written
- [ ] `probe run --all` green for phases 0–5

## Predict

- [ ] Write the exact in-transaction statement sequence for `GET /items?id=eq.1`,
      committed before reading `MainTx.hs`
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–4
- [ ] Enumerate the differences against the real sequence after reading

## By hand, in psql — before any code

- [ ] Run the `BEGIN / SET LOCAL role / SET LOCAL request.jwt.claims / SELECT` sequence
      manually
      — *accept:* `current_setting` returns your claims inside the transaction
- [ ] **Break it:** use `SET` instead of `SET LOCAL`, commit, and observe the setting
      persisting on the connection
      — *accept:* you can state exactly what a pooled connection leaks to the next
        request
- [ ] Write a table with RLS and a policy reading a claim; prove it filters
- [ ] Break the policy deliberately and watch rows appear
      — *accept:* `how-to/write-a-policy-that-reads-claims.md` is written from this

## Minimal pool

- [ ] `asyncpg` pool in `runtime/app_state.py`, size and timeout from config
      — *accept:* enough to run a transaction; retry and backoff explicitly
        `TODO(phase 10)`
- [ ] Acquisition-timeout error distinct from a query error
      — *accept:* different response; `Retry-After` present on the 503

## The transaction

- [ ] `MainTx` union: `NoDbTx(DbResult)` | `DbTx(Session)`
      — *accept:* `NoDbTx` genuinely avoids opening a connection, tested
- [ ] `BEGIN` with isolation level from config
- [ ] Read-only mode driven by routine volatility from phase 2
      — *accept:* a `VOLATILE` routine in a read-only transaction produces upstream's
        error
- [ ] `SET LOCAL role` from the auth result
      — *accept:* **`SET LOCAL`, never `SET`**; a comment states why, citing the §1
        experiment
- [ ] All transaction GUCs, in upstream's order
      — *accept:* statement text matches phase 5's `tx_vars`; every GUC has a ledger
        row
- [ ] `search_path` from `db-schemas` + `db-extra-search-path`
- [ ] Pre-request function, inside the transaction, after the GUCs
      — *accept:* it can read the GUCs, and a raise from it surfaces as upstream's
        error
- [ ] Nonexistent role produces upstream's specific error

## Result decoding

- [ ] `DbResult` / `ResultSet`: rows, body, count
- [ ] Count per `Prefer: count=` — `none`, `exact`, `planned`, `estimated`
      — *accept:* one test each; `estimated` uses the `explain` snippet from phase 5
- [ ] GUC-set headers and status captured for phase 7
      — *accept:* recorded and passed through, even though phase 7 renders them

## Rollback and isolation

- [ ] `Prefer: tx=rollback`
      — *accept:* data unchanged **and** the response still contains it; both asserted
- [ ] Each configurable isolation level demonstrably takes effect

## Error mapping

- [ ] Postgres errors → `PgError`
- [ ] The anonymous-role flag affecting exposed detail, as
      [`App.hs:230`](../../../src/PostgREST/App.hs) computes it
      — *accept:* the same failing request produces different bodies for authenticated
        versus anonymous, matching upstream

## Stubs

- [ ] Claims stubbed with an obvious constant and `TODO(phase 8)`
      — *accept:* impossible to mistake for real verification

## Verify

- [ ] `probe run corpus/phase-6/` green
- [ ] `probe trace` shows your statement sequence matching the binary's
- [ ] `probe run --all` green for phases 0–5
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/one-transaction-per-request.md` — with `In PostgREST`
- [ ] `explanation/how-rls-sees-the-request.md` — **diagram mandatory**
- [ ] `reference/transaction-variables.md` — **ledger**, every GUC, source, visibility
- [ ] `reference/isolation-and-rollback.md`
- [ ] `how-to/write-a-policy-that-reads-claims.md`
- [ ] `tutorials/watch-a-transaction.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
