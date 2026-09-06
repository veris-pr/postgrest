# docs — config

**Phase:** 9 · **Study folder:** [`../../modules/config/`](../../modules/config/)

## Source of truth

- [`src/PostgREST/Config.hs`](../../../src/PostgREST/Config.hs)
- [`src/PostgREST/Config/Database.hs`](../../../src/PostgREST/Config/Database.hs)
- [`src/PostgREST/Config/Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs)
- [`src/PostgREST/Config/PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs)
- [`src/PostgREST/CLI.hs`](../../../src/PostgREST/CLI.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `configure-from-the-database.md` | planned | Setting and reloading in-database configuration. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `options.md` | planned | Scope ledger: every option, source, default, reloadability. |
| `conf-grammar.md` | planned | Scope ledger of the .conf format, cited to parser and corpus. |
| `cli-subcommands.md` | planned | Scope ledger of the command-line contract. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `three-sources-and-precedence.md` | planned | The merge rules and the bootstrap boundary. |
| `reloadable-vs-restart.md` | planned | The split, and the architectural reason for it. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
