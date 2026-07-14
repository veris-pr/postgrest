# Explain: Content negotiation & media types

**Why this exists:** PostgREST speaks several media types and the rules for
which one you get (and which one you must send) are non-obvious. This explains
the model.

## Negotiation: `Accept`

The client proposes a media type with `Accept`; PostgREST picks the first it
supports, else `406 Not Acceptable`. Supported:

| Media type | Use |
|---|---|
| `application/json` | default; array of objects |
| `application/vnd.pgrst.object+json` | single object (to-one) |
| `application/vnd.pgrst.array+json` | array (explicit) |
| `application/vnd.pgrst.object+json;nulls=stripped` | object, `null` fields omitted |
| `text/csv` | CSV with header row |
| `application/openapi+json` | OpenAPI (API root) |

The response always carries `Content-Type: <type>; charset=utf-8`.

## Why `vnd.pgrst.object+json`

A to-one embed (`projects?select=clients(name)`) returns an object, but the
top-level result is still an *array* of rows. To get a single bare object
(e.g. `GET /projects?id=eq.1` returning `{...}` not `[{...}]`), negotiate
`application/vnd.pgrst.object+json`. PostgREST then takes the first row and
returns it as an object; if there's no row you get `null` (or, with
`;nulls=stripped`, an empty object).

This keeps `application/json` (the default) unambiguous: a top-level array is
always an array, and objects only appear nested.

## `nulls=stripped`

For sparse/optional fields, `;nulls=stripped` drops keys whose value is `null`
from the JSON object. Useful for partial updates and large sparse rows.

## Sending bodies: `Content-Type`

Mutations and RPC accept:

- `application/json` — object or array (default).
- `text/csv` — header row + rows; converted to `json_to_recordset` input.
- `application/x-www-form-urlencoded` — form fields; RPC reads args from them
  directly (no JSON wrapping).
- `text/plain` — raw text, for single-text-arg RPC.
- (binary for `bytea` args)

The body's `Content-Type` decides how PostgREST parses it; the *response*
media type is decided by `Accept` independently.

## Profile selection

When multiple schemas are exposed (`PGRST_DB_SCHEMAS=api,internal`), pick one
per request:

- `Accept-Profile: internal` — read from `internal`.
- `Content-Profile: internal` — write / call RPC in `internal`.

Default is the first schema in `PGRST_DB_SCHEMAS`. A profile that isn't
exposed → `406`.

## Why CSV is first-class

CSV is a streaming, low-overhead format ideal for exports and bulk loads.
Because PostgREST generates it from the same query plan as JSON, a `?select=`
projection works identically in both. Embedded relations in CSV are
JSON-encoded into the cell (CSV has no nesting).

## The OpenAPI media type

`GET /` with `Accept: application/openapi+json` (or per `openapi-mode`) returns
the generated Swagger 2.0 document. This is *not* FastAPI-style
route-generated docs — it's computed from the schema cache describing the
exposed tables and functions. See [The schema cache](the-schema-cache.md).

## What this means for you

- `Accept` picks the response shape; `Content-Type` picks the request shape.
  They're independent.
- Use `application/vnd.pgrst.object+json` when you want one row, not an array.
- Use `text/csv` for bulk export; `application/x-www-form-urlencoded` for
  form-post clients.
- With multiple schemas, `Accept-Profile`/`Content-Profile` selects the
  namespace.

## Cross-references

- [How-to: use CSV and other formats](../how-tos/use-csv-and-other-formats.md)
- [Reference: Media types](../reference/media-types.md)
- [Reference: HTTP headers](../reference/http-headers.md)