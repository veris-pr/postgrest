# Docs — Runtime

Module guide: [../../modules/runtime/README.md](../../modules/runtime/README.md)
· Work order: [../../modules/runtime/HOWTO.md](../../modules/runtime/HOWTO.md)
· Phase: 10

**Ports:** `src/PostgREST/{AppState,Listener,Debounce,Admin,Client,TimeIt}.hs, Cache/Sieve.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 10 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `add-a-table-without-restarting.md` | 10 | planned | Create a table in psql and query it through the port, no restart. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `reload-the-schema-cache.md` | 10 | planned | Trigger a reload three ways and measure how long each takes. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `app-state.md` | 10 | planned | Scope ledger: every piece of shared state, its type, who writes it. |
| `admin-endpoints.md` | 10 | planned | Scope ledger: every admin endpoint and its response. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `state-that-changes-under-you.md` | 10 | planned | The server mutates its own config and schema cache while serving. What must be atomic, and what merely needs to be eventually right. |
| `reload-without-restart.md` | 10 | planned | From NOTIFY to a new table being queryable: the full chain, including the debounce. |
| `readiness-versus-liveness.md` | 10 | planned | Two different questions, two different endpoints, and why conflating them breaks deployments. |
