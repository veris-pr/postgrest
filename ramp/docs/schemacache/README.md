# Docs — Schema cache

Module guide: [../../modules/schemacache/README.md](../../modules/schemacache/README.md)
· Work order: [../../modules/schemacache/HOWTO.md](../../modules/schemacache/HOWTO.md)
· Phase: 2

**Ports:** `src/PostgREST/SchemaCache.hs and src/PostgREST/SchemaCache/*`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 2 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `read-your-own-schema.md` | 2 | planned | Build the cache for a two-table schema and print it. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `run-the-catalog-queries-by-hand.md` | 2 | planned | Extract upstream's SQL and run it in psql against your own database. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `catalog-queries.md` | 2 | planned | Scope ledger: every catalog query upstream runs, what it returns, whether the port runs it. |
| `cache-contents.md` | 2 | planned | The shape of the cache: tables, columns, relationships, routines, representations, media handlers, timezones. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `what-the-server-must-know.md` | 2 | planned | Why a REST layer over Postgres needs a cached copy of the catalog at all, and what breaks when it is stale. |
| `relationship-inference.md` | 2 | planned | How foreign keys become embeddable relationships, and how cardinality is decided. |
