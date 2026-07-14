# Reference: Query DSL

The query-string grammar PostgREST accepts. Authoritative for `select`,
filters, logic, order, range, embeds, `columns`, `on_conflict`.

## `select`

```
select = field ("," field)*
field  = [alias ":"] column [json_path] ["::" cast] ["." agg "()" ["::" aggcast]]
        | embed
embed  = [alias ":"] relation "(" select ")" ["!" hint] ["!" join] ["!" order] ["!" limit] ["!" inner]
        | "..." relation "(" select ")"            (spread)
```

- `alias` — output key name. `projectId:id`.
- `column` — bare identifier or double-quoted (`"from"`). Joined by `-` if the
  name contains hyphens (use `"..."` otherwise).
- `json_path` — `->key` (jsonb) / `->>key` (text) / `->idx` / `->>idx` (idx may
  be negative). Chainable.
- `cast` — Postgres type: `::text`, `::int`, `::numeric(10,2)`, `::date`.
- `agg` — `sum` / `avg` / `count` / `max` / `min` (needs `db-aggregates-enabled`).
- `relation` — a related table/view name; resolved via FK in the schema cache.
- `hint` — FK constraint name to disambiguate (`!client_id_fkey`).
- `join` — `inner` (alias `!inner`) or `left` (default).
- `order` — `order(col[.asc|.desc][.nullsfirst|.nullslast],…)`.
- `limit` — `limit(N)`; pair with `offset(N)` via `order`+`limit`.
- spread `...rel(...)` — flatten embed columns into the parent row.

## Filters

```
<col>=<op>.<value>          # simple
<col>=not.<op>.<value>      # negated
<col>=<op>.<value>&<col2>=<op>.<v>   # AND (multiple params)
and=(<f>,<f>,…)             # nested AND
or=(<f>,<f>,…)              # nested OR
```

`value` is URL-decoded. Lists: `(v1,v2,...)`. Strings with special chars:
double-quote or URL-encode. See [Filter operators](filter-operators.md).

## `order`

```
order = term ("," term)*
term  = col["::cast"] [.asc|.desc] [.nullsfirst|.nullslast]
       | relation "(" col [.dir] [.nulls] ")"     (embed order)
```

Default direction `asc`; default nulls follow Postgres (`nullsfirst` for
`desc`, `nullslast` for `asc`).

## Range / pagination

```
limit=N&offset=M            # query-string
Range: <start>-<end>         # HTTP header (zero-indexed, inclusive end)
```

Intersection of both applies. Response:

```
Content-Range: <start>-<end>/<total|*>
206 Partial Content  |  200 OK  |  416 Range Not Satisfiable
```

`?limit=0` → empty array (headers only). Total is `*` unless
`Prefer: count=exact|planned|estimated`.

## `columns` (write whitelist)

```
?columns=col1,col2
```

Restricts which body keys are inserted/updated (mass-assignment defence).
Applied to `POST`/`PATCH`/`PUT`.

## `on_conflict` (upsert target)

```
?on_conflict=<col|constraint>
```

Names the `ON CONFLICT` target for `PUT` upserts. Default is the PK.

## `and` / `or` / `not` nesting

```
and=(a,b)            or=(a,b)            not.<op>.<v>
or=(and.(a,b),c)
```

`not.` negates an operator; `not` inside `and`/`or` negates a sub-expression.

## Reserved params

`select`, `order`, `limit`, `offset`, `and`, `or`, `columns`, `on_conflict`.
Anything else is treated as a column filter (`<col>=<op>.<value>`).