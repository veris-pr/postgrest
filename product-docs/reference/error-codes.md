# Reference: Error codes

Stable PGRST codes and Postgres SQLSTATEs PostgREST surfaces. HTTP status in
parentheses.

## Request-parsing (PGRST1XX) — 400 unless noted

| Code | Meaning |
|---|---|
| `PGRST100` | generic API request error |
| `PGRST107` | unknown column / bad `select` field |
| `PGRST108` | embed referenced in filter/order/limit but not in `select` (`NotEmbedded`) |
| `PGRST123` | aggregates used but `db-aggregates-enabled=false` |

## Schema-cache / plan (PGRST2XX)

| Code | Meaning | Status |
|---|---|---|
| `PGRST200` | no FK relationship for an embed (`NoRelBetween`) | 400 |
| `PGRST201` | multiple FK relationships match an embed (ambiguous) | 300 |
| `PGRST202` | RPC function not found (`NoRpc`) | 404 |
| `PGRST205` | generic schema-cache error | 404 |
| `PGRST002` | schema cache not loaded yet | 503 |

## Auth / JWT (PGRST3XX) — carry `WWW-Authenticate: Bearer`

| Code | Meaning | Status |
|---|---|---|
| `PGRST300` | JWT secret missing but token sent | 500 |
| `PGRST301` | JWT decode / signature failure | 401 |
| `PGRST302` | token required but absent | 401 |
| `PGRST303` | JWT claims invalid (`exp`/`nbf`/`aud`) | 401 |

## Postgres SQLSTATEs (from MainTx)

| SQLSTATE | Meaning | Status |
|---|---|---|
| `23505` | unique_violation | 409 |
| `23503` | foreign_key_violation | 409 |
| `42501` | insufficient_privilege | 403 (authed) / 401 (anon) |
| `08*` | connection exception | 503 |
| `09*` | triggered action exception | 500 |
| `0L*` | invalid grantor | 403 |
| `0P*` | invalid role specification | 403 |
| other | — | 500 (default) |

## Error body shape

```json
{
  "code": "PGRST201",
  "message": "...",
  "details": <varies or null>,
  "hint": "... or null"
}
```

`details` is structured (e.g. candidate relationships for `PGRST201`). `hint`
is actionable text. Verbosity controlled by
`PGRST_CLIENT_ERROR_VERBOSITY=verbose|basic`.

## Special statuses

- `206 Partial Content` — page is a strict subset of the result set.
- `201 Created` — successful insert (with `Location`).
- `204 No Content` — successful mutation, no body.
- `416 Range Not Satisfiable` — range past the end.
- `406 Not Acceptable` — unsupported `Accept` / profile.
- `503` + `Retry-After: 1` — schema cache not ready.