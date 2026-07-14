# Reference: Media types

Media types PostgREST produces and consumes.

## Response (negotiated via `Accept`)

| Media type | Shape | Notes |
|---|---|---|
| `application/json` | array of objects | default |
| `application/vnd.pgrst.object+json` | single object | to-one / scalar single; `null` if no row |
| `application/vnd.pgrst.object+json;nulls=stripped` | object, nulls omitted | sparse rows |
| `application/vnd.pgrst.array+json` | array | explicit array form |
| `text/csv` | header row + rows | embedded relations JSON-encoded in cells |
| `application/openapi+json` | Swagger 2.0 | API root only |
| `application/vnd.pgrst.plan` | explain plan | needs `db-plan-enabled` |

All responses carry `charset=utf-8`.

## Request body (set via `Content-Type`)

| Media type | Parsed as |
|---|---|
| `application/json` | object or array → `json_to_recordset` |
| `text/csv` | header row + rows → converted to JSON |
| `application/x-www-form-urlencoded` | form fields; RPC reads args directly |
| `text/plain` | raw text (single-text-arg RPC) |
| binary | for `bytea` args |

## RPC return-kind → body shape

| Function returns | `application/json` |
|---|---|
| scalar single | bare value |
| scalar setof | array of scalars |
| composite single | object |
| composite setof | array of objects |
| `void` | empty, `204` |

## Profile selection (multi-schema)

| Header | Purpose |
|---|---|
| `Accept-Profile: <schema>` | read from this schema |
| `Content-Profile: <schema>` | write / RPC in this schema |

Default = first schema in `PGRST_DB_SCHEMAS`. Unknown profile → `406`.

## Negotiation failure

`Accept` PostgREST can't satisfy → `406 Not Acceptable`.