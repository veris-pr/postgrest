# query — **the wall**

**Ports:** [`Query.hs`](../../../src/PostgREST/Query.hs) ·
[`SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs) (**712**) ·
[`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) (284) ·
[`Statements.hs`](../../../src/PostgREST/Query/Statements.hs) (121) ·
[`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs)
**Phase:** 5 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/query/README.md`](../../docs/query/README.md)

---

## Read this first

This is the phase that takes longer than any two others combined, and
[`../../PLAN.md`](../../PLAN.md) §6 names it as the wall on purpose. Two things
follow:

1. **The gate is SQL-text parity**, not row parity. Returning the same rows by a
   different query means you did not understand the query. That is the whole point of
   this phase, so the bar cannot be lowered without deleting the phase's value.
2. **If it stalls, split it** — plain reads, then embedded reads, then mutations, then
   RPC — and keep the gate on each slice rather than weakening it.

This module is also the project's **security boundary**. Every identifier and literal
that reaches Postgres passes through `sql_fragment.py`.

---

## What this module is

Stage 4: `ActionPlan` becomes SQL. Pure — no database access, no I/O. That purity is
what makes SQL-text parity testable at all, and it is worth preserving even where
upstream's own boundary is fuzzier.

`MainQuery` has five fields ([`Query.hs:35`](../../../src/PostgREST/Query.hs)):

| Field | What it is |
|---|---|
| `tx_vars` | transaction GUCs — **runs on every request** |
| `pre_req` | the pre-request function, if configured |
| `main` | the actual query |
| `openapi` | a triple of snippets, for the OpenAPI path only |
| `explain` | for `Prefer: count=estimated` |

Upstream's own comment notes that only one of `main`/`openapi`/`explain` runs per
request, and that this will be tidier once OpenAPI leaves core. Port the shape as it
is; do not pre-emptively "fix" it.

## The central idea: embedding as LATERAL + json_agg

A tree of resources becomes **one statement**. Roughly:

```sql
SELECT
  "projects"."name",
  COALESCE("tasks_agg"."tasks", '[]') AS "tasks"
FROM "public"."projects"
LEFT JOIN LATERAL (
  SELECT json_agg(...) AS "tasks"
  FROM "public"."tasks"
  WHERE "tasks"."project_id" = "projects"."id"
) AS "tasks_agg" ON TRUE
```

Recursively, one `LATERAL` per embed level. That is why the whole response can be
assembled in the database and streamed out, and why upstream does not do client-side
joining.

**The shape above is illustrative, not authoritative.** Read
[`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) for the real thing
and match it textually — aliases, `COALESCE` placement, and quoting all count.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`sql_fragment.py`](../../pyrest/query/sql_fragment.py) | `SqlFragment.hs` | **First, with its escaping tests before anything consumes it.** The security boundary |
| [`query_builder.py`](../../pyrest/query/query_builder.py) | `QueryBuilder.hs` | The recursive tree walk |
| [`statements.py`](../../pyrest/query/statements.py) | `Statements.hs` | Final assembly: main read, main write, main call |
| [`pre_query.py`](../../pyrest/query/pre_query.py) | `PreQuery.hs` | `tx_var_query`, `pre_req_query`. Phase 6 depends on it |
| [`__init__.py`](../../pyrest/query/__init__.py) | `Query.hs` | `main_query` → `MainQuery` |

## Key concepts to carry over

**`Fragment` is not a string.** Upstream's `Snippet` carries SQL text *and*
parameters, composes, and cannot be accidentally interpolated. The port's `Fragment`
must do the same. **No f-strings, no `.format()`, no concatenation with user data,
ever** — this is stated in [`../../PLAN.md`](../../PLAN.md) §2, in
[`../../HOWTO.md`](../../HOWTO.md), and in
[`../../KICKSTART.md`](../../KICKSTART.md) because it is the one rule whose violation
is a vulnerability rather than a bug.

**Identifiers and literals escape differently.** Identifiers are quoted and internal
quotes doubled; literals become parameters. Conflating them is the classic injection
path. `SqlFragment.hs` is 712 lines largely because it takes this seriously — read
every function.

**Parameters are not always possible.** Some positions in SQL cannot be
parameterised (identifiers, some `ORDER BY` forms). Those must be escaped instead, and
each such position is a place to be sure. Find them all and list them in
`reference/fragments.md`.

**Aliases are generated deterministically.** Text parity requires your generated
alias names to match upstream's. Read how they are derived rather than inventing a
scheme.

**`tx_vars` runs on every request**, including ones that do not otherwise touch the
database in an interesting way. Phase 6 executes it; this phase builds it.

## Parity traps

- **Whitespace and newlines are part of the text.** Upstream uses
  `neat-interpolation` for multi-line SQL. Decide your normalization rule for
  whitespace **once**, write it into `probe/normalize.py`, and document it — do not
  make ad-hoc allowances case by case.
- **Column order in generated SQL** follows the plan, which follows the catalog. A
  phase-2 ordering slip surfaces here as a text diff.
- **`COALESCE` around aggregates** — an empty embed must be `[]`, not `null`. Easy to
  omit; changes the response shape.
- **`LIMIT`/`OFFSET` placement** differs between the outer query and inside a
  `LATERAL`.
- **`!inner` becomes a different join**, not a filter.
- **Aggregate embeds** change the subquery's select list substantially.
- **Upserts** use `ON CONFLICT`, and the conflict target depends on the plan.
- **`RETURNING`** is present or absent depending on `Prefer: return=`.
- **Prepared statements** — upstream can disable them
  (`PreparedStatementsSpec.hs` exists). Note the difference; the generated text may
  vary.
- **Hostile identifiers.** Quotes, backslashes, null bytes, unicode, and very long
  names. One test class each, and this is the phase's most important test suite.

## Deliberately deferred

| Thing | To |
|---|---|
| Executing anything | phase 6 |
| The OpenAPI snippet's *content* | phase 7 (the field exists here) |
| `EXPLAIN` output parsing | phase 7 |
| Query logging (`QueryObs`) | phase 11 |
