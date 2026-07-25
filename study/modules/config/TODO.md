# TODO — config

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md) — the option catalogue is ideal
delegation work.

## Predict

- [ ] Predict the full precedence order across env, file, and in-DB config.
      *Accept:* committed before reading. **Not delegable.**
- [ ] Predict reloadable-vs-restart for 15 options. *Accept:* committed first;
      score afterwards.
- [ ] Predict which options cannot come from the database, and state the rule
      rather than the list. *Accept:* a structural answer.

## Read

- [ ] Read [`CLI.hs`](../../../src/PostgREST/CLI.hs). *Accept:* every subcommand
      run at least once, with a note on what it is for.
- [ ] Read the `AppConfig` record in
      [`Config.hs`](../../../src/PostgREST/Config.hs). *Accept:* options grouped
      into families.
- [ ] Find the `.conf` parser and read it against
      [`test/io/configs/`](../../../test/io/configs/). *Accept:* the grammar's
      comment, quoting, and type rules stated.
- [ ] Read the validation logic. *Accept:* you can say where parsing ends and
      validation begins.
- [ ] Read [`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs).
      *Accept:* the in-DB config query, the role-settings query, and the PG
      version query all identified.
- [ ] Read [`Config/Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs) and
      [`Config/PgVersion.hs`](../../../src/PostgREST/Config/PgVersion.hs).
      *Accept:* the Phase 2 version-gating question closed.

## Experiment

- [ ] Set one option in two sources, then three; verify precedence with
      `dump-config`. *Accept:* matches prediction, or the miss is explained.
- [ ] Write a `.conf` file exercising every syntactic feature.
      *Accept:* accepted by the binary; each feature noted.
- [ ] Set an option in the database, `NOTIFY`, confirm via `dump-config`.
      *Accept:* the change observed without a restart.
- [ ] Find an option that cannot be set in-database; explain structurally.
      *Accept:* the bootstrap boundary stated as a rule.
- [ ] Probe validation failures: invalid values, invalid combinations, malformed
      connection strings in both forms. *Accept:* cases in
      `probe/corpus/phase-9/`.
- [ ] Check whether `dump-config` redacts secrets. *Accept:* answered, with the
      operational implication noted.
- [ ] Test a reload that fails partway. *Accept:* the behaviour documented.

## Catalogue

- [ ] `[delegable]` `docs/config/reference/options.md` — scope ledger: every
      option, env var name, type, default, source(s), reloadable, validation
      rule, citation. *Accept:* nothing omitted; defaults copied exactly.
- [ ] `[delegable]` `docs/config/reference/conf-grammar.md` — scope ledger of the
      file grammar's syntactic features, cited to parser and corpus.
- [ ] `[delegable]` `docs/config/reference/cli-subcommands.md` — scope ledger of
      every subcommand and flag.

## Document

- [ ] `docs/config/explanation/three-sources-and-precedence.md` — the merge rules
      and the bootstrap boundary. **Not delegable.**
- [ ] `docs/config/explanation/reloadable-vs-restart.md` — the split and the
      architectural reason behind it. **Not delegable.**
- [ ] `docs/config/how-to/configure-from-the-database.md` — from your experiment.

## Ledger

- [ ] What does `Config.hs` do that your docs do not cover?

## Contribution opportunity

- [ ] A complete option reference with reloadability marked is operationally
      valuable and easy to let drift. If yours is more complete than upstream's,
      that is a documentation contribution. *Accept:* an issue or PR, or a note.

## Open questions

- [ ] Is reload atomic? What is the state after a partial failure?
- [ ] Are secrets redacted in `dump-config`, and is that configurable?
- [ ] Can in-database config change the database connection itself — and if it
      appears to, what actually happens?
- [ ] How are unknown options in a `.conf` file treated — ignored, or an error?
