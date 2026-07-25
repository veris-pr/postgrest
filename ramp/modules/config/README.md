# config

**Ports:** [`Config.hs`](../../../src/PostgREST/Config.hs) (**805**) ·
[`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs) (207) ·
[`JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs) ·
[`PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs) ·
[`Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs) ·
[`CLI.hs`](../../../src/PostgREST/CLI.hs) (144) ·
[`Version.hs`](../../../src/PostgREST/Version.hs)
**Phase:** 9 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/config/README.md`](../../docs/config/README.md)

---

## What this module is

The phase that pays off eight phases of `TODO(phase 9)` markers. Every earlier module
hardcoded what it needed; this one makes it real.

**Three sources, one precedence rule:**

```
   environment variables  ─┐
   .conf file             ─┼──▶  AppConfig  ──▶ reloadable? ──▶ live updates
   in-database settings   ─┘                    restart-only? ──▶ fixed at boot
```

In-database config is the unusual one and the one worth understanding: settings live in
the database as role settings, so a deployment can be reconfigured with SQL, and — with
the listener in phase 10 — without a restart.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`pg_version.py`](../../pyrest/config/pg_version.py) | `PgVersion.hs` | Version type and the minimum-version gate. First, trivial |
| [`jspath.py`](../../pyrest/config/jspath.py) | `Config/JSPath.hs` | JSPath parser. **Phase 8 built a minimum — finish it here, do not duplicate** |
| [`proxy.py`](../../pyrest/config/proxy.py) | `Config/Proxy.hs` | Proxy URI parsing; feeds phase 7's OpenAPI output |
| [`__init__.py`](../../pyrest/config/__init__.py) | `Config.hs` | `AppConfig`, env + file, precedence. The bulk |
| [`database.py`](../../pyrest/config/database.py) | `Config/Database.hs` | In-DB config, PG version, role settings queries |
| [`../cli.py`](../../pyrest/cli.py) | `CLI.hs` | Four commands |
| [`../version.py`](../../pyrest/version.py) | `Version.hs` | `pretty_version`, `docs_version` |

## Four commands

From [`CLI.hs`](../../../src/PostgREST/CLI.hs):

| Command | Flag | What it does |
|---|---|---|
| `CmdRun` | *(default)* | run the server |
| `CmdDumpConfig` | `--dump-config` | print the resolved config and exit |
| `CmdDumpSchema` | `--dump-schema` | print the schema cache and exit — you used this in phase 2 |
| `CmdReady` | `--ready` | an HTTP client checking the admin readiness endpoint, via `Client.hs` |

`CmdReady` is a *client* command: it does not start a server, it queries one. Note the
`Command = Run RunCommand | Client ClientCommand` split.

## Key concepts to carry over

**`--dump-config` is the parity gate, and it is a good one.** Byte-comparable output for
every config in [`test/io/configs/`](../../../test/io/configs/) — upstream's own fixtures,
covering combinations you would not invent.

**Reloadable versus restart-only is a real distinction.** Some settings change under a
running server; others are structural — the port to bind, the socket path. Which is which
is upstream's decision and it must be reproduced, because phase 10's reload depends on it.

**In-DB config comes from role settings.** `Config/Database.hs` queries them, along with
the PG version and role settings used elsewhere. That query runs at startup and on reload.

**The minimum PG version is enforced.** `ExitUnsupportedPgVersion` is an observation
(phase 11) and the server refuses to start below it.

**Config is re-read per request.** Phase 1 ported that
([`App.hs:152`](../../../src/PostgREST/App.hs)); this is the phase where it starts to
matter, because now the value can actually change.

## Parity traps

- **The `.conf` grammar is `configurator-pg`'s**, not INI, not TOML. Read the parser and
  the fixtures — string escaping, comments, and nesting are all specific.
- **Env var names are derived mechanically** (`PGRST_DB_URI`, `PGRST_JWT_SECRET`, …).
  Derive them the same way; do not hand-maintain a mapping that will drift.
- **Precedence must be exact** when all three sources set one option. Read it; do not
  assume the obvious order.
- **`--dump-config` output ordering and formatting** are part of the comparison.
- **Invalid values produce specific errors** — `ConfigInvalidObs` exists as an
  observation, so the message text is real surface.
- **Some options are lists** with their own separator rules (`db-schemas`,
  `db-extra-search-path`).
- **`db-uri` may be a connection string or a URI**, and may come from a file.
- **JSPath overlaps phase 8.** Do not build a second parser; finish the one phase 8
  started and delete any duplicate.

## Deliberately deferred

| Thing | To |
|---|---|
| Reloading config on `SIGUSR2` / `NOTIFY` | phase 10 |
| `ConfigSucceededObs` / `ConfigReadErrorObs` observations | phase 11 |
| The admin `/config` endpoint | phase 10 |
