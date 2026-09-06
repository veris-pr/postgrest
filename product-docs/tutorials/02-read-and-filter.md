# Tutorial: Read & filter

**Goal:** learn the read DSL — `select`, filters, `order`, ranges, and `and`/
`or`/`not` logic — so you can express any read query over HTTP.

This tutorial builds on [Serve your first API](01-serve-your-first-api.md).
Examples use a table `api.projects(id, name, client_id)` plus `api.clients(id,
name)`. For the exhaustive operator list see
[Filter operators reference](../reference/filter-operators.md).

## 1. Pick columns with `select`

`select` is a comma-separated list of fields. A field is a column (optionally
aliased, cast, with a JSON path, or aggregated):

```sh
curl '.../projects?select=id,name'
# [{"id":1,"name":"Windows 7"}, ...]

curl '.../projects?select=project_id:id,project_name:name'
# [{"project_id":1,"project_name":"Windows 7"}, ...]   (aliased)

curl '.../projects?select=name::text'                     # cast
curl '.../projects?select=id,count()'                     # aggregate (needs db-aggregates-enabled)
```

Double-quote a name to use reserved words or special characters:
`select="from","to"`. JSON path access uses `->`/`->>` (covered in
[How-to: shape the response](../how-tos/shape-response-with-select.md)).

## 2. Filter with operators

The pattern is `?<column>=<op>.<value>`:

```sh
?id=eq.1            # = 1
?id=gt.2            # > 2
?id=gte.2&id=lte.4  # >= 2 and <= 4 (multiple params = AND)
?name=like.Windows*    # LIKE 'Windows%'
?name=ilike.windows*    # ILIKE (case-insensitive)
?id=in.(1,3,5)         # IN (1,3,5)
?client_id=is.null     # IS NULL
?client_id=not.is.null  # IS NOT NULL
```

A few operators take arrays/ranges and use Postgres containment/overlap:
`cs` (`@>` contains), `cd` (`<@` contained), `ov` (`&&` overlap),
`sl`/`sr`/`nxr`/`nxl` (range bounds), `adj` (adjacent).

Full-text search: `fts`/`plfts`/`phfts`/`wfts`.

## 3. Combine with `and` / `or` / `not`

Top-level query params are AND-joined. For OR, or to nest, use the `and`/`or`
params with a parenthesised expression:

```sh
# id = 1 OR id = 5
?or=(id.eq.1,id.eq.5)

# (client_id > 1) AND (client_id IS NOT NULL)
?and=(client_id.gt.1,client_id.not.is.null)

# nested: (id=1 AND name like W*) OR id=5
?or=(id.eq.1,name.like.W*),id.eq.5
```

Negate an operator with the `not.` prefix: `?client_id=not.is.null`,
`?id=not.in.(1,2)`.

## 4. Order

`order` is comma-separated `column[.asc|.desc][.nullsfirst|.nullslast]`:

```sh
?order=id.desc
?order=name.asc,id.desc          # tie-break
?order=id.desc.nullsfirst        # nulls first
```

Order inside an embedded relation uses the embed syntax (see
[Tutorial: Embed relationships](04-embed-relationships.md)).

## 5. Limit, offset, range

Three ways to bound the result set:

```sh
?limit=2&offset=1        # query-string pagination
```

Or via the HTTP `Range` header (RFC 7233 style):

```sh
curl -H "Range: 0-1" ...
```

PostgREST intersects the header range with `?limit`/`?offset`. The response
carries `Content-Range: <start>-<end>/<total>` and a status of `206 Partial
Content` when the page is a strict subset, `200 OK` when it covers everything,
`416 Range Not Satisfiable` when the range is past the end.

`?limit=0` returns zero rows (an empty array) — useful for "does anything
match?" checks via headers only.

## 6. Count the total

By default the total is `*` (unknown). Ask for it with the `Prefer` header:

```sh
curl -i '.../projects?select=id' -H "Prefer: count=exact"
# Content-Range: 0-4/5
# Preference-Applied: count=exact
```

Three count modes:

- `count=exact` — `SELECT count(*)` (accurate, costs a scan).
- `count=planned` — Postgres' planner estimate (cheap, approximate).
- `count=estimated` — planner estimate, refined to exact past a threshold.

## What you learned

- `select` picks/aliases/casts columns; `*` is the default.
- Filters are `<col>=<op>.<value>`; multiple params AND; `and`/`or`/`not` nest.
- `order` is column + direction + nulls handling.
- Pagination via `limit`/`offset` or the `Range` header; `Content-Range` back.
- `Prefer: count=exact|planned|estimated` materialises the total.

## Next

- [Tutorial: Create, update, delete](03-create-update-delete.md)
- [How-to: filter with operators](../how-tos/filter-with-operators.md) (every operator)
- [Reference: Filter operators](../reference/filter-operators.md)