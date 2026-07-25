# Docs — Pipeline

Module guide: [../../modules/pipeline/README.md](../../modules/pipeline/README.md)
· Work order: [../../modules/pipeline/HOWTO.md](../../modules/pipeline/HOWTO.md)
· Phase: 1

**Ports:** `src/PostgREST/App.hs, main/Main.hs, src/PostgREST/{Cors,Network,Unix}.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 1 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `serve-one-table.md` | 1 | planned | From an empty database to a working GET against one table. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `trace-one-request.md` | 1 | planned | Get a response and the SQL that produced it side by side. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `stages.md` | 1 | planned | Scope ledger: each stage, its upstream function, its input and output type, its status in the port. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `seven-stages.md` | 1 | planned | The request path as seven stages, the type crossing each boundary, and the three places a request is rejected without touching the database. |
| `config-is-re-read-per-request.md` | 1 | planned | The handler re-reads config on every request instead of closing over it. What that buys, and what it costs. |
