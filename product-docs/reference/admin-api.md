# Reference: Admin API

The second HTTP socket PostgREST serves, for operations. Enabled with
`PGRST_ADMIN_SERVER_PORT` (or `admin-server-unix-socket`). Keep it private —
do not expose alongside the public API.

## Endpoints

| Path | Method | Purpose |
|---|---|---|
| `/liveness` | GET | `200` if the process is up (cheap liveness). |
| `/ready` | GET | `200` if schema cache loaded + listener on; `503` otherwise. Used by load balancers. |
| `/config` | GET | the resolved config (like `dump-config`). |
| `/reload` | POST | trigger a config + schema reload (same as `SIGUSR2`/NOTIFY `reload config`). |
| `/schema-cache` | GET | the loaded schema cache (like `dump-schema`). |
| `/metrics` | GET | Prometheus text-format metrics. |

## `/ready` semantics

`200` only when:

- the schema cache is loaded (not mid-reload), and
- the LISTEN connection is established (if `db-channel-enabled=true`).

Otherwise `503` + `Retry-After`. A rolling deploy should wait on `/ready`
before routing traffic.

## `/metrics`

Prometheus exposition format. Includes pool stats, schema cache load
success/fail counts, query time, timeouts. Scrape with the standard Prometheus
HTTP pull.

## Security

The admin socket has no built-in auth. Bind it to a private interface
(`admin-server-host=127.0.0.1`) or a unix socket
(`admin-server-unix-socket=/run/postgrest-admin.sock` + mode `660`), and put a
reverse proxy or firewall in front. `/reload` and `/config` are powerful —
treat them as privileged.

## Unix socket mode

`admin-server-unix-socket-mode` (default `660`) sets the filesystem
permissions. Group-read lets a sidecar process in the same group access it.