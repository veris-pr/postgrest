# Docs — MainTx

Module guide: [../../modules/maintx/README.md](../../modules/maintx/README.md)
· Work order: [../../modules/maintx/HOWTO.md](../../modules/maintx/HOWTO.md)
· Phase: 6

**Ports:** `src/PostgREST/MainTx.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 6 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `watch-a-transaction.md` | 6 | planned | Follow one request's transaction in the Postgres log, statement by statement. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `write-a-policy-that-reads-claims.md` | 6 | planned | Write an RLS policy against the JWT, then break it deliberately. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `transaction-variables.md` | 6 | planned | Scope ledger: every GUC set per transaction, its source, its visibility to SQL. |
| `isolation-and-rollback.md` | 6 | planned | Isolation levels, read-only mode, Prefer: tx=rollback. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `one-transaction-per-request.md` | 6 | planned | The transaction is the unit of a request. What is set inside it, in what order, and why the order matters. |
| `how-rls-sees-the-request.md` | 6 | planned | The chain from a bearer token to a policy reading request.jwt.claims. |
