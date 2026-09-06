# How-to: shape the response with `select`

**Task:** pick, alias, cast, traverse, and aggregate columns in a GET
response.

Assumes [Tutorial: Read & filter](../tutorials/02-read-and-filter.md).

## Pick columns

```sh
?select=id,name
?select=*                 # all columns (default)
```

## Alias

```sh
?select=projectId:id,projectName:name
# [{"projectId":1,"projectName":"Windows 7"}, ...]
```

## Cast

```sh
?select=id::text
?select=price::numeric(10,2)
?select=created_at::date
```

## JSON path

`->` keeps JSONB; `->>` returns text:

```sh
?select=data->tags           # jsonb array
?select=data->>name          # text
?select=data->items->>0      # array index (negative ok)
```

Chain: `?select=meta->>lang`.

## Aggregates

Requires `PGRST_DB_AGGREGATES_ENABLED=true`:

```sh
?select=count(),sum(price),avg(price),max(price),min(price)
?select=client_id,count()           # group by client_id
```

Mixing non-aggregated columns with aggregates turns them into the `GROUP BY`
keys — like SQL. Wrap in a cast if you want a specific type:
`?select=sum(price)::numeric(10,2)`.

## Spread an embed (flatten)

```sh
?select=id,name,...clients(name)
# client columns inlined into the row, not nested under "clients"
```

Alias spread fields to avoid collisions:
`?select=id,...clients(client_name:name)`.

## Double-quote reserved/special names

```sh
?select="from","to","order"
```

## Embed (nest a relation)

```sh
?select=id,name,clients(name)           # to-one → object
?select=id,name,projects(name)          # to-many → array
```

Full embed control (`!order`, `!limit`, `!inner`, `!hint`, spread) lives in
[Tutorial: Embed relationships](../tutorials/04-embed-relationships.md) and
[Reference: Query DSL](../reference/query-dsl.md).

## Gotchas

- `select` is the *only* param that controls output shape. Filters and order
  never change which keys appear.
- Aliases apply to the output key only; filters still use the column name:
  `?select=n:name&name=like.W*`.
- Unknown column → `PGRST107` / 400.