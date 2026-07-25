# Docs — ApiRequest

Module guide: [../../modules/apirequest/README.md](../../modules/apirequest/README.md)
· Work order: [../../modules/apirequest/HOWTO.md](../../modules/apirequest/HOWTO.md)
· Phase: 3

**Ports:** `src/PostgREST/ApiRequest.hs, src/PostgREST/ApiRequest/*, RangeQuery.hs, MediaType.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 3 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `parse-a-hostile-query-string.md` | 3 | planned | Take a deliberately nasty select= and walk it through the parser by hand. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `add-an-operator.md` | 3 | planned | Add a filter operator end to end, parser through SQL, with the cases that must accompany it. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `query-grammar.md` | 3 | planned | The grammar, as a grammar. Derived from QueryParams.hs. |
| `operators.md` | 3 | planned | Scope ledger: every filter operator, the SQL it becomes, its status in the port. |
| `prefer-header.md` | 3 | planned | Scope ledger: every Prefer token and value. |
| `select-modifiers.md` | 3 | planned | Casts, aliases, JSON paths, spread, aggregates, hints. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `why-a-hand-written-parser.md` | 3 | planned | The query string is not a query string in the ordinary sense. Why upstream parses it by hand, and what the grammar actually is. |
| `parse-versus-resolve.md` | 3 | planned | ApiRequest parses without knowing the schema; Plan resolves against it. Why the split exists and which errors belong on which side. |
