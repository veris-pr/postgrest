# Reference: CLI

The `postgrest` binary. Subcommands are mutually exclusive flags; default is
`run`. Precedence: `--dump-config` > `--dump-schema` > `--ready` > `run`.

```
postgrest [FILENAME] [--dump-config] [--dump-schema] [--ready]
          [-v|--version] [-e|--example]
```

## Subcommands

| Flag | Behaviour |
|---|---|
| *(none)* / `run` | serve the API. Optional `FILENAME` = path to a `.conf` file. |
| `--dump-config` | print the resolved config and exit. |
| `--dump-schema` | print the loaded schema cache as JSON and exit (debug; structure unstable). |
| `--ready` | hit the admin `/ready` endpoint and exit (health probe). |
| `-v`, `--version` | version banner and exit. |
| `-e`, `--example` | print an example `.conf` and exit. |

## Config sources (precedence)

1. Env vars (`PGRST_*`).
2. `.conf` file (`FILENAME` arg, or `PGRST_CONFIG_FILE`).
3. In-DB `db-config` (when `db-config=true`).
4. Built-in defaults.

## `run`

Reads config, opens the pool, loads the schema cache, starts the main socket
(and admin socket if `admin-server-port` is set), installs signal handlers,
serves. SIGTERM/SIGINT = graceful shutdown; SIGUSR1 = reload schema;
SIGUSR2 = reload config.

## `dump-config`

Resolves and prints config in `.conf` syntax — the exact values that would be
used at `run`. Use to verify env + file + defaults merge correctly.

## `dump-schema`

Prints the loaded schema cache as JSON: tables, columns, relationships,
routines. Structure is for debugging, not a stable API. Requires a reachable
DB (loads the cache first).

## `ready`

Makes an HTTP request to the admin server `/ready` and exits `0` if healthy,
non-zero otherwise. Use in container orchestrators / load balancers.

## Environment

All `PGRST_*` env vars (see [Configuration](configuration.md)) are read on
every command. `POSTGREST_BIN` is used by the test harness, not the binary.