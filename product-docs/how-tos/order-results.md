# How-to: order results

**Task:** sort results, including on embedded relations and with NULL handling.

Assumes [Tutorial: Read & filter](../tutorials/02-read-and-filter.md).

## Top-level order

`?order=<col>[.asc|.desc][.nullsfirst|.nullslast],…`

```sh
?order=id.desc
?order=name.asc,id.desc            # tie-break
?order=id.desc.nullsfirst          # nulls first
?order=created_at.asc.nullslast
```

Default direction is `asc`; default nulls placement follows Postgres
(`nullsfirst` for `desc`, `nullslast` for `asc`).

## Order by an aggregate or computed column

If `db-aggregates-enabled=true`:

```sh
?select=client_id,count()&order=count.desc
```

## Order inside an embed

Embeds have their own `!order(...)`:

```sh
?select=id,name,projects(name)!order(name.asc)!limit(3)
```

## Order by an embedded column

You can order the *parent* by a property of an embedded relation:

```sh
?select=id,name,clients(name)&order=clients.name.asc
```

This requires the embed to be in `select`; PostgREST pushes the order into the
`LATERAL` join. (For an embed without spreading, this orders the parent set.)

## Cast before ordering

```sh
?order=code::int.asc            # cast text code to int for natural sort
```

## Gotchas

- `order` applies to the final result set. For determinism in paginated reads
  *always* include a unique tie-breaker (e.g. `id`), or pages can shift.
- JSON-path columns: `?order=data->>name.asc`.