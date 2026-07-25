# Docs — Error

Module guide: [../../modules/error/README.md](../../modules/error/README.md)
· Work order: [../../modules/error/HOWTO.md](../../modules/error/HOWTO.md)
· Phase: 7

**Ports:** `src/PostgREST/Error.hs, src/PostgREST/Error/Types.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 7 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `trigger-one-error-per-family.md` | 7 | planned | Produce one error from each PGRST family and read the body. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `raise-a-structured-error-from-sql.md` | 7 | planned | RAISE from a function so the server returns your code, message, details, and hint. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `pgrst-codes.md` | 7 | planned | Scope ledger: every PGRST code, its HTTP status, its message, its port status. |
| `pg-error-mapping.md` | 7 | planned | Postgres SQLSTATE to HTTP status mapping. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `errors-carry-remediation.md` | 7 | planned | PostgREST errors tell you what to do next. Why the hint field is a design commitment rather than a nicety. |
| `error-body-shape.md` | 7 | planned | The four-field body, and why it stays stable across every error family. |
