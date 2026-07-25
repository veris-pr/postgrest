# Docs — Response

Module guide: [../../modules/response/README.md](../../modules/response/README.md)
· Work order: [../../modules/response/HOWTO.md](../../modules/response/HOWTO.md)
· Phase: 7

**Ports:** `src/PostgREST/Response.hs and src/PostgREST/Response/*`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 7 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `make-sql-set-a-header.md` | 7 | planned | Set a response header and status from inside a SQL function. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `predict-status-and-headers.md` | 7 | planned | Work out the full status line and headers for an edge case before running it. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `status-codes.md` | 7 | planned | Scope ledger: every status the server can return and the condition producing it. |
| `response-headers.md` | 7 | planned | Scope ledger: every header, its source, its status in the port. |
| `openapi-output.md` | 7 | planned | The generated document's shape, section by section. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `the-contract-surface.md` | 7 | planned | Status and headers are the API. Which are computed where, and why Content-Range is harder than it looks. |
| `sql-can-set-headers.md` | 7 | planned | Response GUCs: how a SQL function reaches out and changes the HTTP response. |
