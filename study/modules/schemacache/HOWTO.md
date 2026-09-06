# HOWTO — study the schema cache

Phase 2. The technique that makes this phase tractable: **run the queries, read
the output**. Do not try to read 1,228 lines of embedded SQL as prose.

---

## 1. Predict what PostgREST can know

Before opening anything. Given the io fixture database, write down:

- What must PostgREST know to answer `GET /projects?select=id,clients(name)`?
- What must it know to reject `?select=nonexistent(x)` with a *good* error?
- What must it know to call `/rpc/getitemrange`?
- What must it know to answer `Accept: text/csv`?
- What must it know to validate a timezone in a query?

Then list the fields you think its cache holds. **Commit this before reading.**

**Verify:** compare against
[`SchemaCache.hs:81`](../../../src/PostgREST/SchemaCache.hs). You will miss at
least two fields, and *which* two tells you where your model of PostgREST is
thin.

---

## 2. Read `Relationship.hs` first — all 73 lines

Small, dense, and the conceptual core of the module. `Cardinality`, `Junction`,
`ComputedRelationship`.

**Verify:** you can state, unaided, how PostgREST distinguishes O2M from M2O
given that both come from the same foreign key.

**Gotcha:** `O2O` carries an `isParent` flag. Work out why a one-to-one
relationship needs a direction at all — the answer explains an embedding
behaviour you will hit in Phase 4.

---

## 3. Extract the catalog queries and run them

The technique for this phase.

1. Pull the SQL out of `SchemaCache.hs` into standalone `.sql` files.
2. Run each against the io fixture database in `psql`.
3. Read the **output**, not the query.

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec db psql -U postgrest_test postgrest_test -f /path/to/relationships.sql
```

**Verify:** you can point at a row in the relationships output and name the
foreign key in the fixture schema that produced it.

**Gotcha:** these queries are long and use CTEs heavily. Run them a CTE at a time
— materialize the first, look at it, then add the next. Reading a 200-line query
top to bottom is not a strategy.

---

## 4. Perturb the schema and watch the cache change

The best experiment available in this module.

1. Dump the cache: `postgrest --dump-schema`.
2. In `psql`, add a table with a foreign key.
3. Trigger a reload (`NOTIFY pgrst, 'reload schema'`).
4. Dump again. Diff.

**Predict the diff before you run it** — how many new relationship entries does
one new foreign key produce? The answer is not one, and getting it wrong is the
most instructive moment in the phase.

**Verify:** you can predict the diff for a new FK, a new view over the table, and
a new junction table.

**Gotcha:** a junction table produces M2M entries *plus* the M2O/O2M entries for
its own two foreign keys. This is where the "not one" comes from.

---

## 5. Study relationship inference through views

The largest and hardest part of `SchemaCache.hs`. PostgREST traces a view's
columns back to their source tables to infer relationships *through* the view.

**Verify:** create a view over a table with a foreign key; confirm you can embed
through the view; then create a view that breaks the inference (aggregate the
column, or wrap it in an expression) and confirm you cannot. Predict which
breaks it before testing.

**Gotcha:** this is the mechanism behind a large share of upstream "cannot find
relationship" issues. Understanding it well makes you unusually useful on the
issue tracker — a cheap, real contribution from Phase 2.

---

## 6. Read `Routine.hs`

Functions, parameters, volatility, return types, media handlers.

**Verify:** you can explain why `FuncVolatility`
([`Routine.hs:46`](../../../src/PostgREST/SchemaCache/Routine.hs)) matters to
PostgREST — what does it change about how a function is called?

**Gotcha:** the answer connects to `InvokeMethod = Inv | InvRead Bool`
([`ApiRequest/Types.hs:51`](../../../src/PostgREST/ApiRequest/Types.hs)) and to
transaction mode in Phase 6. Volatility is not bookkeeping; it changes the HTTP
verb semantics.

---

## 7. Read the remaining small files

`Identifiers.hs`, `Table.hs`, `Representations.hs`. Fast — 152 lines together.
Note the insertion-ordered `ColumnMap` and ask why ordering was worth a type.

---

## 8. Document

- `catalog-to-cache.md` — **diagram mandatory**: catalog tables → queries →
  cache fields. Draw from memory, then correct.
- `relationship-kinds.md` — scope ledger of every cardinality, how it is
  detected, and what it enables.
- `run-the-catalog-queries-yourself.md` — the extraction procedure, so it is
  repeatable when upstream changes the queries.

---

## Done when

- You write, unaided, SQL that finds every foreign key between two schemas.
- You explain M2M detection through a junction table.
- You predict the `dump-schema` diff for a new FK, a new view, and a new junction
  table — and are right.
- You explain relationship inference through views, including a case that breaks
  it.
- You can name all seven `SchemaCache` fields and what each enables.
- The three docs are written.

---

## Gotchas

- **Do not skim.** Stated three times deliberately.
- **`dump-schema` output is large.** Diff it, do not read it.
- **The fuzzy index is not a relationship mechanism.** It only powers error
  hints. Do not build a theory on it.
- **Version-gated queries exist.** Some catalog access differs by PostgreSQL
  version; note where, and connect it to `Config/PgVersion.hs` in Phase 9.
- **Timezone names are cached for a reason.** Work out why a REST layer needs a
  list of valid timezone names — the answer is a Phase 3 parsing concern.
