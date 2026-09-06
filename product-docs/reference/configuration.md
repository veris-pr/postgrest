# Reference: Configuration

Mechanical reference for PostgREST configuration. Env vars use the `PGRST_`
prefix; equivalent keys go in a `.conf` file (key = value, `#` comments, no
quotes for most values).

## Database

| Key | Default | Description |
|---|---|---|
| `db-uri` | `postgresql://` | libpq DSN. Falls back to `PG*` env for missing parts. |
| `db-schemas` | `public` | comma-separated list of exposed schemas. First is default for reads. |
| `db-anon-role` | *(none)* | Postgres role for unauthenticated requests. |
| `db-config` | `true` | read in-DB config (`db-config` table in exposed schema). |
| `db-pre-config` | *(none)* | function/role to run pre-config. |
| `db-root-spec` | *(none)* | custom root OpenAPI spec path. |
| `db-extra-search-path` | `public` | extra schemas in `search_path`. |
| `db-max-rows` | *(none)* | global row cap. Per-request `limit` can be smaller, never larger. |
| `db-pre-request` | *(none)* | function run before every request (set context GUCs). |
| `db-prepared-statements` | `true` | use prepared statements. |
| `db-plan-enabled` | `false` | serve `application/vnd.pgrst.plan` explain output. |
| `db-aggregates-enabled` | `false` | allow `select=count(),sum(...)` etc. |
| `db-tx-end` | `commit` | `commit` / `commit-allow-override` / `rollback`. |
| `db-timezone-enabled` | `true` | expose `request.timezone` GUC. |
| `db-hoisted-tx-settings` | *(empty)* | function-level settings applied at tx level. |
| `db-channel` | `pgrst` | LISTEN/NOTIFY channel name. |
| `db-channel-enabled` | `true` | enable LISTEN/NOTIFY reload. |
| `db-pool` | `10` | max pool connections. |
| `db-pool-acquisition-timeout` | `10` | seconds to wait for a connection. |
| `db-pool-max-lifetime` | `1800` | max connection lifetime (s). |
| `db-pool-max-idletime` | `30` | max idle time (s). |
| `db-pool-automatic-recovery` | `true` | recover the pool after DB loss. |

## JWT / auth

| Key | Default | Description |
|---|---|---|
| `jwt-secret` | *(none)* | HS symmetric secret (or base64 if `*-is-base64`). Enables JWT verification. |
| `jwt-secret-is-base64` | `false` | decode the secret from base64. |
| `jwt-aud` | *(empty)* | required `aud` claim. |
| `jwt-role-claim-key` | `.role` | JSPath to the role claim in the token. |
| `jwt-cache-max-entries` | `1000` | JWT verification cache size; `0` disables. |

RS/ES asymmetric + JWK set: pass a JWK document via `jwt-secret` (see
[Auth explanation](../explanations/authentication-and-rls.md)).

## Server

| Key | Default | Description |
|---|---|---|
| `server-host` | `!4` | bind address (`!4`=IPv4, `!6`, `*`=all, `!localhost`…). |
| `server-port` | `3000` | main socket port. |
| `server-unix-socket` | *(none)* | unix socket path (instead of TCP). |
| `server-unix-socket-mode` | `660` | octal mode for the unix socket. |
| `server-cors-allowed-origins` | *(empty)* | comma-separated origins for CORS. |
| `server-trace-header` | *(none)* | request-id header to echo. |
| `server-timing-enabled` | `false` | emit `Server-Timing` header. |

## Admin server

| Key | Default | Description |
|---|---|---|
| `admin-server-host` | *(= server-host)* | admin bind address. |
| `admin-server-port` | *(none = disabled)* | admin port; empty string disables. |
| `admin-server-unix-socket` | *(none)* | admin unix socket. |
| `admin-server-unix-socket-mode` | `660` | octal mode. |

## OpenAPI

| Key | Default | Description |
|---|---|---|
| `openapi-mode` | `follow-privileges` | `follow-privileges` / `ignore-privileges` / `none` — controls what the spec exposes. |
| `openapi-security-active` | `false` | add security scheme to spec. |
| `openapi-server-proxy-uri` | *(empty)* | base URL the spec advertises. |

## Logging / behaviour

| Key | Default | Description |
|---|---|---|
| `log-level` | `error` | `crit` / `error` / `warn` / `info` / `debug` — access-log tier gating. |
| `log-query` | `false` | log generated SQL. |
| `client-error-verbosity` | `verbose` | `verbose` / `basic` — detail in client error bodies. |
| `url-use-legacy-target-names` | `true` | allow referencing embeds by relation name (deprecated). |

## Precedence

env var > `.conf` file > in-DB `db-config` > built-in default. Reload
(`NOTIFY reload config` / `SIGUSR2` / admin `/reload`) re-reads env + file +
in-DB config and role settings.

## `.conf` syntax

```
# comment
db-uri = postgresql://postgres@localhost/postgres
db-schemas = api
db-anon-role = web_anon
log-level = info
```

Lists (`db-schemas`, `server-cors-allowed-origins`, `db-extra-search-path`,
`db-hoisted-tx-settings`) are comma-separated. Booleans are `true`/`false`.