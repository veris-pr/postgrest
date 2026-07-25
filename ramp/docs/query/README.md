# Docs — Query

Module guide: [../../modules/query/README.md](../../modules/query/README.md)
· Work order: [../../modules/query/HOWTO.md](../../modules/query/HOWTO.md)
· Phase: 5

**Ports:** `src/PostgREST/Query.hs and src/PostgREST/Query/*`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 5 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `predict-the-sql.md` | 5 | planned | Predict the exact SQL for an embedded read, including the LATERALs, then check it. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `diff-generated-sql.md` | 5 | planned | Compare the port's SQL against upstream's for the same request. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `fragments.md` | 5 | planned | Scope ledger: every SQL fragment, what it emits, its status in the port. |
| `generated-sql.md` | 5 | planned | Canonical generated SQL per action, annotated line by line. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `embedding-as-lateral-json.md` | 5 | planned | How a tree of resources becomes one SQL statement, and why LATERAL plus json aggregation rather than joins. |
| `one-statement-per-request.md` | 5 | planned | Why the whole response is assembled in the database rather than in the server. |
| `escaping-is-the-security-boundary.md` | 5 | planned | Every identifier and literal that reaches SQL, where it is escaped, and how to prove a new code path is covered. |
