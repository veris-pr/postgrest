# How-to: paginate and range

**Task:** page through results and know the total count.

Assumes [Tutorial: Read & filter](../tutorials/02-read-and-filter.md).

## Three ways to bound the page

1. **Query string** — `?limit=N&offset=M`.
2. **`Range` header** — RFC 7233 `Range: <start>-<end>` (zero-indexed,
   inclusive end).
3. **Both** — PostgREST intersects them.

```sh
curl '.../projects?limit=2&offset=1'
curl -H "Range: 0-1" .../projects
```

## The response

- Status `200 OK` if the page covers the full set.
- Status `206 Partial Content` if the page is a strict subset.
- Status `416 Range Not Satisfiable` if the range is past the end.

Headers:

```
Content-Range: <start>-<end>/<total>     # total is '*' unless you ask for count
Content-Location: /projects?...         # canonical query, for caching
```

## Get the total

`Content-Range` shows `*` until you request a count with `Prefer`:

```sh
curl -i '.../projects?select=id' -H "Prefer: count=exact"
# Content-Range: 0-4/5
# Preference-Applied: count=exact
```

Modes:

- `count=exact` — accurate `count(*)`, costs a scan on large tables.
- `count=planned` — planner estimate, cheap, may drift.
- `count=estimated` — estimate, refined to exact when close.

## Cap rows globally

`PGRST_DB_MAX_ROWS=N` caps every request's row count (safety against
unbounded scans). Per-request `?limit` can be *smaller*, never larger.

## Zero-row probe

`?limit=0` returns `[]` — useful to inspect headers (e.g. count) without
transferring rows.

## Offset gotcha

Large `offset` is slow (Postgres still scans past it). For deep pagination
prefer keyset pagination via a filter: `?id=gt.<last_seen_id>&order=id.asc&limit=N`.