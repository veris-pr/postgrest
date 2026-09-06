# PREREQUISITES — maintx

The gate before Phase 6.

## Concept self-test

- [ ] You can explain what a PostgreSQL transaction guarantees, and what the four
      isolation levels differ on. → [`../../READING.md`](../../READING.md)
      *Level 1*
- [ ] You can explain `SET` versus `SET LOCAL` and why the difference matters on
      a pooled connection. → *Level 1*
- [ ] You can explain `set_config` and `current_setting`, including the
      missing-ok argument. → *Level 1*
- [ ] You can write a row-level security policy and enable it on a table.
      → *Level 1*
- [ ] You can explain `SET ROLE` and how privileges are evaluated after it.
      → *Level 1*
- [ ] You can explain function volatility and what a read-only transaction
      forbids. → *Level 1*
- [ ] You can explain what `pg_db_role_setting` holds. → *Level 1*
- [ ] You can read a monad-transformer stack in a type signature (`ExceptT Error
      SQL.Transaction`) and say what each layer contributes. → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green**, with SQL tracing showing all statements including
      `BEGIN`/`COMMIT` and the `SET LOCAL` calls.
- [ ] **Phase 2 green.** Function volatility and routine settings come from the
      schema cache.
- [ ] **Phase 5 green.** You know what statement is being executed here; this
      phase is about the envelope around it.
- [ ] `psql` access with rights to create a table and a policy — you will need
      your own table, not the fixture's.

## Read first

- [ ] [`README.md`](README.md) — especially the statement-sequence sketch and the
      note on GUCs as the HTTP-to-PostgreSQL bridge.
- [ ] Your own
      [`../../docs/query/explanation/the-source-cte.md`](../../docs/query/explanation/the-source-cte.md)
      — mutation SQL is what this transaction wraps.

## Why this phase punches above its size

273 lines, and it contains PostgREST's entire authorization story. The server
performs no permission checks of its own: it sets a role and some settings, and
PostgreSQL does the rest. If that sounds like a gap, this is the phase that shows
it is a design — and it is the single most reusable idea in the codebase.
