# PREREQUISITES — config (phase 9)

Unaided, before phase 9 opens. This is the most mechanical phase in the project, so the
gate is correspondingly light — the work is exhaustiveness, not difficulty.

---

## Working prerequisites

- [ ] **Phase 8 green.** Upstream's JWT io tests pass; phase 6's claims stub has been
      replaced with real verification.
- [ ] Phase 8's JSPath parser exists and its tests pass — **this phase finishes it rather
      than replacing it.**
- [ ] `probe run --all` green for phases 0–8.
- [ ] `--dump-schema` from phase 2 still works; this phase wires it properly.

## Configuration as a subject

- [ ] You can explain why an application would accept configuration from more than one
      source, and what problem a precedence rule solves.
- [ ] You can explain what makes a setting *structural* — unchangeable without a restart —
      versus merely a value. Name three of each for a web server.
- [ ] You can explain why in-database configuration is attractive for a service whose only
      dependency is that database — **before** reading upstream's rationale.
- [ ] You can explain what would break if two settings that must change together could
      change independently.

## Postgres

- [ ] You can set and read a role setting (`ALTER ROLE … SET …`) and explain its scope.
      → [level 5](../../READING.md#level-5--transactions-roles-and-row-level-security)
- [ ] You can query the server version programmatically and compare versions correctly.
      → [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
- [ ] You can explain what a connection string is and what a `postgres://` URI adds.
      → level 2

## Parsing — lightly

- [ ] You can write a small parser for a line-oriented config format with comments and
      quoted strings. → [level 3](../../READING.md#level-3--parsers-and-grammars) — much
      less demanding than phase 3
- [ ] You can explain why deriving env var names mechanically beats a hand-maintained
      mapping for ~60 options.

## CLI

- [ ] You can build a CLI with subcommands and flags in Python, and explain the difference
      between a flag that selects a mode and one that sets a value. → level 0
- [ ] You can explain why `--ready` is a client command rather than a server mode.

## Reading Haskell

- [ ] You can read `optparse-applicative` code and extract the accepted commands and
      flags. → [level 1](../../READING.md#level-1--reading-haskell) +
      `optparse-applicative` docs
- [ ] You can read an 800-line module of mostly-flat option definitions and treat it as
      data rather than logic. → level 1
- [ ] You can read `configurator-pg`'s grammar from its parser. → level 1

## Scaffold docs you must have read

- [ ] `docs/pipeline/explanation/config-is-re-read-per-request.md` — **required.** You
      wrote it in phase 1; this is the phase where the re-read starts to matter, because
      the value can now change.
- [ ] `docs/auth/reference/jwt-config.md` — those options land in this phase's ledger.
- [ ] Every `TODO(phase 9)` marker in the codebase — literally. `grep` them; they are the
      accumulated scope of this phase.

---

## If several boxes are unchecked

Few will be — this phase's difficulty is volume, not concept. The one thing worth
preparing is a tolerance for exhaustiveness: the options ledger is the largest reference
doc in the scaffold, it has to be complete before implementation starts, and the temptation
to implement first and catalogue later is exactly what makes it incomplete.
