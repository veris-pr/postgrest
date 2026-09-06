# TOREAD — config

Phase 9's reading slice. Short, and mostly in-repo.

---

## Before predicting (stage 1)

**From this repository:**
- [`test/io/configs/`](../../../test/io/configs/) — skim only. You are about to
  predict precedence, and seeing the file format first makes the prediction
  concrete rather than abstract.

**Your own earlier docs:**
- [`../../docs/schemacache/explanation/catalog-to-cache.md`](../../docs/schemacache/explanation/catalog-to-cache.md)
  — version gating is answered this phase.

---

## Before `CLI.hs` (stage 2)

**Source:**
- [`CLI.hs`](../../../src/PostgREST/CLI.hs) — 144 lines.

**Background:**
- `optparse-applicative`'s documentation — enough to read applicative option
  parsing. One page; the style is otherwise slightly puzzling.

---

## Before the `AppConfig` record (stage 3)

**Source:**
- [`Config.hs`](../../../src/PostgREST/Config.hs) — the `AppConfig` declaration
  first, as a catalogue. The rest of the file after.

**External:**
- postgrest.org — the configuration reference page. Read it *now* with the record
  in hand and diff the two: options in the code but not the docs, and vice versa.
  This is a reliable source of small, welcome documentation contributions.

---

## Before the grammar work (stage 4)

**From this repository:**
- [`test/io/configs/`](../../../test/io/configs/) — properly this time, every
  file. This is the grammar's real specification.
- [`test/io/test_cli.py`](../../../test/io/test_cli.py) — the assertions about
  `dump-config` output, which is where the formatting contract is written down.

**From [`../../READING.md`](../../READING.md):**
- *Level 3 — Parsing*: nothing new, but you are reading another hand-written
  parser. Your Phase 3 experience transfers directly.

---

## Before the in-database work (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the manual on `ALTER DATABASE … SET` and
  `ALTER ROLE … SET`, and on `pg_db_role_setting`.

**Source:**
- [`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs) — all 207
  lines.

**Your own earlier docs:**
- [`../../docs/maintx/reference/request-gucs.md`](../../docs/maintx/reference/request-gucs.md)
  — role settings appear in both places, and the two uses are worth
  distinguishing clearly.

---

## Before `PgVersion.hs` (stage 8)

**Source:**
- [`Config/PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs) — 40 lines.
- The version-gated queries you catalogued in Phase 2 — re-read them with the
  constants in view.

---

## Deliberately not yet

- `AppState.hs` and `Listener.hs` — *how* a reload is triggered and applied is
  Phase 10. Here you care that reload exists and which options honour it.

---

## Docs you will write

In [`../../docs/config/`](../../docs/config/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `three-sources-and-precedence.md` | explanation | The merge rules and the bootstrap boundary |
| `reloadable-vs-restart.md` | explanation | The split, and the architectural reason for it |
| `options.md` | reference | Scope ledger: every option, source, default, reloadability. Likely contribution candidate |
| `conf-grammar.md` | reference | Scope ledger of the file format, cited to parser and corpus |
| `cli-subcommands.md` | reference | Scope ledger of the command-line contract |
| `configure-from-the-database.md` | how-to | From your own experiment |

**`reloadable-vs-restart.md` is required reading for Phase 10**, which studies
the machinery that makes reload possible.
