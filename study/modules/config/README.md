# config — three sources, one truth

**Covers:** [`Config.hs`](../../../src/PostgREST/Config.hs) (805) ·
[`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs) (207) ·
[`CLI.hs`](../../../src/PostgREST/CLI.hs) (144) ·
[`Config/Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs) (77) ·
[`Config/PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs) (40)
— 1,273 LOC *(plus [`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs),
studied in [`../auth/`](../auth/))*
**Phase:** 9

The fourth-largest module in the codebase, which is surprising until you see
what it does: PostgREST reads configuration from **three independent sources**,
merges them by precedence, validates the result, and can reload most of it
without a restart.

The genuinely unusual one is the third: configuration stored **inside the
database being served**, so a deployment can be reconfigured with SQL.

---

## The three sources

| Source | Where | Reloadable |
|---|---|---|
| Environment variables | `PGRST_*` | on restart |
| Configuration file | the `.conf` grammar | on `SIGUSR2` / `NOTIFY` |
| In-database | `db-config`, read via `Config/Database.hs` | on `NOTIFY` |

Precedence between them is a rule you should predict before reading. Getting it
wrong in production is a classic operational failure, which makes it a good
prediction target.

**The `.conf` grammar is its own thing.** PostgREST uses a `configurator`-style
file format, not INI, not YAML, not TOML. [`test/io/configs/`](../../../test/io/configs/)
is the corpus of what it accepts — read it as the grammar's spec.

---

## What each file is for

| File | Role |
|---|---|
| `Config.hs` | the `AppConfig` record, parsing, merging, validation, `dump-config` |
| `Config/Database.hs` | reading in-DB config and role settings; the PG version query |
| `CLI.hs` | subcommands: `run`, `dump-config`, `dump-schema`, `ready` |
| `Config/Proxy.hs` | `openapi-server-proxy-uri` handling |
| `Config/PgVersion.hs` | version constants and gating |

---

## Key concepts

**`dump-config` is a contract, not a debug aid.** It emits the fully-merged
configuration in the file grammar, with defaults commented out. It is
byte-asserted by the io suite, which means the *formatting* is part of the
promise — an odd but defensible position, and worth understanding rather than
judging.

**Most options are reloadable; some are not.** Which is which is a real
architectural statement: anything that changes a socket or a pool cannot be
changed in place. The reloadable/restart split is worth cataloguing precisely.

**In-database configuration is a bootstrap problem.** PostgREST must connect to
the database to read its configuration, so connection settings cannot themselves
come from there. Find the boundary; it explains the option split.

**PostgreSQL version gating exists** because catalog queries differ across
supported versions. This is where Phase 2's version-sensitive queries get their
condition.

**`ready` is a subcommand, not just an endpoint.** `CLI.hs` exposes a client
that queries the admin server — which is why `Client.hs` exists at all.

---

## Traps

- **Assuming the `.conf` grammar is INI.** It is not. Read
  [`test/io/configs/`](../../../test/io/configs/) before theorizing about
  quoting, comments, or types.
- **Assuming precedence is obvious.** Predict it, then check.
- **Missing that validation is separate from parsing.** A syntactically valid
  configuration can still be rejected, with its own error path.
- **Ignoring `dump-config`'s formatting.** Commented defaults, field order, and
  how optional values are rendered are all asserted upstream.
- **Skipping `CLI.hs` as boilerplate.** 144 lines defining the whole
  command-line contract, including two dump subcommands that are the best
  introspection tools available to you in this study.
- **Assuming the connection string is one format.** URI and `key=value` forms are
  both accepted, with different parsing paths.

---

## Docs

[`../../docs/config/`](../../docs/config/)
