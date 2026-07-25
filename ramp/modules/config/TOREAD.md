# TOREAD — config (phase 9)

The lightest reading slice in the project. This phase's work is exhaustiveness, and its
reading is mostly upstream's own option list.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing.

## Before building the ledger — the core reading

**Project docs, and this is the main event:**

- [`docs/references/configuration.rst`](../../../docs/references/configuration.rst) —
  **read completely.** Every option, its default, its accepted sources. This is one half
  of the ledger; `Config.hs` is the other, and reconciling the two is the phase's first
  real task. Any option in one and not the other is a candidate doc bug
  ([`../../PLAN.md`](../../PLAN.md) §7).
- [`docs/references/cli.rst`](../../../docs/references/cli.rst) — the four commands.

**Upstream fixtures — read these as specification:**

- [`test/io/configs/`](../../../test/io/configs/) — **every file.** These are upstream's
  own config fixtures, covering combinations you would not invent, and
  `--dump-config` against them is this phase's gate. Read them before writing the parser
  so you know what grammar you must accept.
- [`test/io/test_cli.py`](../../../test/io/test_cli.py) — runs against your port
  unchanged. Read it early; it is the acceptance test.
- [`test/io/secrets/`](../../../test/io/secrets/) — how JWT secrets are supplied in
  fixtures.

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Version.hs`](../../../src/PostgREST/Version.hs) | ~20 | trivial; done in five minutes |
| 2 | [`Config/PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs) | small | the minimum-version gate |
| 3 | [`Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs) | small | re-read from phase 8; now finish the port |
| 4 | [`Config/Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs) | small | proxy URI validation; feeds phase 7's OpenAPI |
| 5 | [`CLI.hs`](../../../src/PostgREST/CLI.hs) | 144 | the four commands and the `Run`/`Client` split |
| 6 | [`Config.hs`](../../../src/PostgREST/Config.hs) — the option definitions | 805 | **as data, not logic.** Extract the option list mechanically |
| 7 | `Config.hs` — the `.conf` parsing | | the `configurator-pg` grammar in use |
| 8 | `Config.hs` — precedence | | **the one piece of real logic in this phase.** Read carefully |
| 9 | [`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs) | 207 | in-DB config, PG version, role settings queries |

Step 6 is the trap: 805 lines read as logic is a slog, and it is almost entirely
declarative. Extract the options into a table first, then read step 8 — the precedence
rule — properly, because that is the part that can be wrong.

## Before the `.conf` parser

**Support:** `configurator-pg` docs on Hackage — the grammar. It is **not** INI and it is
not TOML; assuming otherwise passes the simple fixtures and fails the interesting ones.

**Curriculum:** [level 3](../../READING.md#level-3--parsers-and-grammars) — nothing new
needed; phase 3's parser work far exceeds what this requires.

## Before `cli.py`

**Support:** `optparse-applicative` docs on Hackage, enough to read `CLI.hs` and see which
flags select modes versus set values. Python's `argparse` docs for the port.

## Before `database.py`

**Curriculum:** the PostgreSQL manual on `ALTER ROLE … SET` and `pg_db_role_setting` —
where in-DB config actually lives.

## Alongside — needed at phase 10

[level 8](../../READING.md#level-8--concurrency-and-state-that-changes-underneath-you) —
Marlow, *Parallel and Concurrent Programming in Haskell* ch 7–10, and the PostgreSQL
manual on `LISTEN`/`NOTIFY`. Phase 10 is the concurrency phase and this one is light
enough to prepare inside. Start now.

---

## Prerequisite scaffold docs

- [`docs/pipeline/explanation/config-is-re-read-per-request.md`](../../docs/pipeline/README.md)
  — **required.** You wrote it in phase 1 to explain a re-read that could not yet matter;
  this is the phase where it does.
- [`docs/auth/reference/jwt-config.md`](../../docs/auth/README.md) — those options join
  this phase's ledger.
- **Every `TODO(phase 9)` marker in the tree.** Literally read them; they are the
  accumulated scope of this phase, written by you across eight phases.

---

## Docs you will write

Phase 9 is open until all seven are off `planned` in
[`../../docs/config/README.md`](../../docs/config/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `three-sources-and-precedence.md` | explanation | The rule, and why in-database config exists at all. `In PostgREST`. |
| `reloadable-versus-restart.md` | explanation | **Phase 10 requires this.** What makes a setting structural. |
| `options.md` | reference | **The largest scope ledger in the scaffold.** Every option: sources, default, reloadable, port status. Exhaustive. |
| `conf-grammar.md` | reference | The `.conf` grammar, derived from upstream's parser, citing it. |
| `cli.md` | reference | **Scope ledger:** every command and flag. |
| `configure-from-the-database.md` | how-to | Move a setting into the database and prove it took effect. |
| `make-one-setting-fight-itself.md` | tutorial | **Last.** All three sources, one option, predict the winner. Clean checkout. |

`options.md` is the ledger where incompleteness is most likely and least visible, since
nobody notices a missing row among sixty. Build it before implementing.
