# How-to: auto-reload on schema change (LISTEN/NOTIFY)

**Task:** keep PostgREST's schema cache in sync with the database without
restarting, using Postgres `LISTEN`/`NOTIFY`.

Assumes [Tutorial: Serve your first API](../tutorials/01-serve-your-first-api.md).

## The mechanism

PostgREST opens a dedicated `LISTEN` connection on a channel (default
`pgrst`). When a process `NOTIFY`s that channel with a recognised payload,
PostgREST reloads the schema cache (and/or config) and serves new requests
with the updated view of the database. Reload is debounced — a burst of
notifications triggers one reload, not many.

Enable with `PGRST_DB_CHANNEL_ENABLED=true` (default) and `PGRST_DB_CHANNEL=pgrst`.

## Reload the schema

```sh
psql -c "notify pgrst, 'reload schema'"
```

Payload semantics:

| `NOTIFY` payload | Effect |
|---|---|
| *(empty)* | reload schema cache |
| `reload schema` | reload schema cache |
| `reload config` | re-read `.conf` + DB settings + role settings; clear JWT cache if secret changed |
| `reload schema` after `reload config` | sees the updated config (serial processing) |

## Reload the config

```sh
psql -c "notify pgrst, 'reload config'"
```

This re-reads the `.conf` file and re-queries `db-config` / role settings, then
swaps the live config. If the JWT secret changed, the JWT cache is cleared.

## From inside the database

A migration or a trigger can fire the notify:

```sql
create function api.notify_reload() returns void as $$
  perform pg_notify('pgrst', 'reload schema');
$$ language sql;

-- after a migration, or in an event trigger:
select api.notify_reload();
```

## Signal alternatives

On Unix you can also:

- `kill -USR1 <pid>` → reload schema cache
- `kill -USR2 <pid>` → reload config
- `kill -TERM/INT <pid>` → graceful shutdown

(Use the admin `/reload` endpoint too — see [Admin API](../reference/admin-api.md).)

## Verify it worked

- Watch the access log / observation events for the reload line.
- Hit `/ready` on the admin socket — it reports schema-cache load status and
  whether the listener is on.
- The first request after a reload may carry a `503` + `Retry-After: 1` if the
  cache isn't ready yet; clients should retry.

## Gotchas

- The LISTEN connection has exponential backoff (cap 32s) if Postgres drops it.
- Reloads are serial: a `reload config` followed by `reload schema` is ordered.
- `db-channel-enabled=false` disables the feature entirely (signal/reload
  endpoint still work).