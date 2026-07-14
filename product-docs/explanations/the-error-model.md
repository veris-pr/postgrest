# Explain: The error model

**Why this exists:** PostgREST's errors look uniform (`{"code":…,"message":…,
"details":…,"hint":…}`) and come with stable PGRST codes. Knowing the model
lets you handle failures programmatically and know where each one originates.

## The shape

Every error response is JSON with this shape:

```json
{
  "code": "PGRST201",
  "message": "Could not embed because more than one relationship was found for 'projects' and 'clients'",
  "details": [ {"…candidate relationship…"} ],
  "hint": "Try changing 'clients' to one of the following: …"
}
```

Fields:

- `code` — the PGRST code (stable across versions). Format `PGRST<cluster><nn>`:
  `1XX` = request-parsing, `2XX` = schema-cache/plan, `3XX` = auth/JWT, plus
  Postgres SQLSTATEs (`23505`, `42501`, …) for DB errors.
- `message` — short human description.
- `details` — optional structured payload (varies by code).
- `hint` — optional actionable suggestion.

The HTTP status follows the code (`400`/`401`/`403`/`404`/`409`/`416`/`500`/`503`).
JWT errors additionally carry `WWW-Authenticate: Bearer`.

## Where each error comes from

Errors map onto the three rejection points of the pipeline:

| Rejection point | Raises | Codes | Status |
|---|---|---|---|
| **ApiRequest** (parse) | `ApiRequestError` | `PGRST1XX` | `400` |
| **Plan** (resolve) | `SchemaCacheError` + subclasses | `PGRST2XX` | `400`/`404` |
| **Auth** (verify) | `JwtDecodeErr`/`JwtClaimsErr`/… | `PGRST3XX` | `401`/`500` |
| **MainTx** (DB) | Postgres SQLSTATE | `23505`, `42501`, `08*`, … | mapped |

So: if you see `PGRST1XX`, the request never hit the DB. `PGRST2XX` means the
schema cache couldn't satisfy the request. `PGRST3XX` means the token failed.
A bare SQLSTATE means Postgres rejected the SQL.

## Common codes

| Code | Meaning | Status |
|---|---|---|
| `PGRST100` | generic API request error | 400 |
| `PGRST107` | column not found / unknown `select` field | 400 |
| `PGRST108` | embed referenced in filter/order but not in `select` (`NotEmbedded`) | 400 |
| `PGRST123` | aggregates used but `db-aggregates-enabled=false` | 400 |
| `PGRST200` | no FK relationship between two resources (`NoRelBetween`) | 400 |
| `PGRST201` | multiple FK relationships match an embed (ambiguous) | 300 |
| `PGRST202` | RPC function not found (`NoRpc`) | 404 |
| `PGRST205` | generic schema-cache error | 404 |
| `PGRST002` | schema cache not loaded yet (startup/reload) | 503 |
| `PGRST300` | JWT secret missing but token sent | 500 |
| `PGRST301` | JWT decode/signature failure | 401 |
| `PGRST302` | token required but absent | 401 |
| `PGRST303` | JWT claims invalid (exp/nbf/aud) | 401 |
| `23505` | unique violation | 409 |
| `23503` | foreign-key violation | 409 |
| `42501` | insufficient privilege | 403 (authed) / 401 (anon) |
| `08*` | connection failure | 503 |

Full table in [Reference: Error codes](../reference/error-codes.md).

## The 503 / Retry-After case

During startup or a reload, the schema cache may be empty. Requests in that
window get `503` + `PGRST002` + `Retry-After: 1`. Clients should retry after
the hint. This is *intentional* — serving against a half-loaded cache would
produce wrong answers.

## DB errors and the `authed` flag

A `42501` (insufficient privilege) maps to `403` *if a role was impersonated*
(authenticated) and `401` otherwise — so the browser prompts for credentials
only when meaningful. This mirrors `Error.mapSQLtoHTTP`.

## Verbosity

`PGRST_CLIENT_ERROR_VERBOSITY=verbose|basic` controls how much
`details`/`hint` text is included in client-facing errors. Lower it in
production to reduce information leakage from malformed requests.

## Why a code catalogue

Stable codes let clients branch on failure type without parsing messages
(which change). The `hint` is for humans; the `code` is for code.

## Cross-references

- [Architecture & request pipeline](architecture-and-request-pipeline.md) —
  the rejection points.
- [Reference: Error codes](../reference/error-codes.md)
- [Authentication & RLS](authentication-and-rls.md) — the `PGRST3XX` cluster.