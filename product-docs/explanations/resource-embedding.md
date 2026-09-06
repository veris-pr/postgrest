# Explain: Resource embedding

**Why this exists:** embedding is PostgREST's most distinctive feature and the
one whose mechanics are least obvious. Understanding the SQL it generates
makes the `select` DSL intuitive.

## The promise

```sh
?select=id,name,clients(name)
```

fetches each project *and* its client in one request, as a nested object —
following a foreign key you defined in Postgres, with no join written by you.

## How it resolves

When the parser sees `clients(name)` inside `select`, the planner:

1. Looks up `clients` in the schema cache (must be an exposed table/view).
2. Searches for a foreign-key relationship between the current table
   (`projects`) and `clients`.
3. Finds `projects.client_id → clients.id`.
4. Determines cardinality from the direction: `projects` holds the FK →
   **to-one** → object.
5. Builds an `Embed` node carrying the join columns
   `[(child_col=client_id, parent_col=id)]` and a recursive child plan
   (`select=name`).

The reverse direction (`clients?select=projects(name)`) finds the same FK
read backwards → **to-many** → array.

## The SQL it generates

PostgREST does **not** emit a flat `LEFT JOIN`. It uses
`LEFT JOIN LATERAL ( <child read query> ) AS <a> ON TRUE` so each embed is a
self-contained subquery that can carry its own filters, order, and limit.

**To-one** (object):

```sql
select
  "id", "name",
  row_to_json(<a>.*)::jsonb as "clients"
from "api"."projects" p
left join lateral (
  select "name" from "api"."clients"
  where "id" = p.client_id      -- FK join condition referencing parent (LATERAL)
) <a> on true
```

`LEFT JOIN` → `null` when no client matches. `!inner` swaps to `INNER JOIN`
and drops the parent row instead.

**To-many** (array):

```sql
left join lateral (
  select json_agg(<a>)::jsonb as <a>
  from (
    select "name" from "api"."projects"
    where "client_id" = c.id     -- reverse FK
    order by "name" asc           -- from !order(...)
    limit 3                       -- from !limit(...)
  ) <a>
) <a> on true
-- parent select: coalesce(<a>.<a>, '[]') as "projects"
```

`COALESCE` returns `[]` when there are no children — the JSON array is never
`null`.

**Many-to-many** through a junction:

```sql
-- from articles, embedding tags through article_tags
left join lateral (
  select json_agg(<a>)::jsonb as <a>
  from (
    select "name" from "api"."tags" t, "api"."article_tags" j  -- junction in FROM
    where j.article_id = a.id       -- junction → parent
      and j.tag_id = t.id           -- junction → child
  ) <a>
) <a> on true
```

The junction table is added to the child's `FROM` automatically; the child
`WHERE` carries both junction→child and junction→parent conditions. You never
name the junction.

## Spread (`...rel`)

`...clients(name)` flattens the embedded columns into the parent row instead
of nesting under a key:

```sql
-- to-one spread
<a>."name" as "name"     -- inlined into parent select
```

To-many spread emits one `json_agg` per spread field (an array column per
field), preserving the array semantics per column.

## Filter parent by embed property

```sh
?select=id,name,clients(name)&clients.name=like.Mi*
```

The filter on `clients.name` is pushed into the embed's `WHERE`, which (via
`INNER`/`!inner` or by the LEFT JOIN's null result) filters the parent set.
You get only projects whose client matches — without denormalising.

## Disambiguation

Two tables can have more than one FK between them (e.g. `created_by` and
`updated_by` both → `users`). PostgREST refuses to guess → `PGRST201` / `300`
with the candidate relationships in `details` and a hint naming the
constraints. Disambiguate with `!hint`:

```sh
?select=id,name,clients(name)!client_id_fkey
```

`!hint` names the FK *constraint* (or a unique column) to use.

## Recursion

Embeds nest: `?select=id,name,clients(name,projects(name))` produces a
three-level tree. Each level is its own `LATERAL` subquery. There is no hard
depth limit, but every level is a join — watch row counts and use `!limit`.

## Why LATERAL and not a flat JOIN

A flat `LEFT JOIN` would denormalise parent rows (one row per child) and
require a post-aggregation to reshape — expensive and order-sensitive.
`LATERAL` lets each embed be its own bounded query with its own `WHERE`/
`ORDER BY`/`LIMIT`, and the parent row stays one row. The JSON aggregation
happens inside the subquery, not in the parent.

## Cross-references

- [Tutorial: Embed relationships](../tutorials/04-embed-relationships.md)
- [The schema cache](the-schema-cache.md) — where relationships come from.
- [Reference: Query DSL](../reference/query-dsl.md) — full `select` grammar.