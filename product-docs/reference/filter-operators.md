# Reference: Filter operators

Every operator accepted in `<col>=<op>.<value>`. Negate any with the `not.`
prefix.

## Comparison (quant)

| Op | SQL | Notes |
|---|---|---|
| `eq` | `=` | default (can be omitted: `?id=1`) |
| `neq` | `<>` | |
| `gt` | `>` | |
| `gte` | `>=` | |
| `lt` | `<` | |
| `lte` | `<=` | |
| `like` | `like` | `*` and `_` are wildcards |
| `ilike` | `ilike` | case-insensitive `like` |
| `match` | `~` | POSIX regex |
| `imatch` | `~*` | case-insensitive regex |

Quantifiers: `<op>=any.(…)` (`= ANY`), `<op>=all.(…)` (`= ALL`).

## Set / array

| Op | SQL | Notes |
|---|---|---|
| `in` | `IN` | `in.(1,2,3)` |
| `notin` | `NOT IN` | |
| `cs` | `@>` | contains |
| `cd` | `<@` | contained |
| `ov` | `&&` | overlap |

## Range types

| Op | SQL | Notes |
|---|---|---|
| `sl` | `<<` | strictly left |
| `sr` | `>>` | strictly right |
| `nxr` | `&<` | not extends right |
| `nxl` | `&>` | not extends left |
| `adj` | `-|-` | adjacent |

## NULL / boolean

| Op | SQL |
|---|---|
| `is.null` | `IS NULL` |
| `is.true` | `IS TRUE` |
| `is.false` | `IS FALSE` |
| `is.unknown` | `IS UNKNOWN` |

Negate: `not.is.null`, etc.

## Full-text search

| Op | SQL function |
|---|---|
| `fts` | `to_tsquery` |
| `plfts` | `plainto_tsquery` |
| `phfts` | `phraseto_tsquery` |
| `wfts` | `websearch_to_tsquery` |

Optional `&language=<cfg>` selects the text-search config; `&weight=<w>` sets
the column weight.

## Value formats

- Numbers / booleans: bare (`id=eq.1`, `done=is.true`).
- Strings: bare if no special chars, else double-quote or URL-encode.
- Lists: `(v1,v2,v3)` — commas inside, URL-encode commas in values.
- JSON/arrays: `[1,2,3]` or `{"a":1}`.
- Date/timestamp: `created_at=gt.2026-01-01` (ISO).

## Type casting

Values are cast to the column's Postgres type automatically. To force a cast
on the value side, write `op.<value>::<type>` (rarely needed).