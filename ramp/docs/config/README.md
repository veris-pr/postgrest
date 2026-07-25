# Docs — Config & CLI

Module guide: [../../modules/config/README.md](../../modules/config/README.md)
· Work order: [../../modules/config/HOWTO.md](../../modules/config/HOWTO.md)
· Phase: 9

**Ports:** `src/PostgREST/Config.hs, src/PostgREST/Config/*, CLI.hs, Version.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 9 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `make-one-setting-fight-itself.md` | 9 | planned | Set the same option in all three sources and predict the winner. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `configure-from-the-database.md` | 9 | planned | Move a setting into the database and prove it took effect. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `options.md` | 9 | planned | Scope ledger: every config option, its accepted sources, its default, its port status. |
| `conf-grammar.md` | 9 | planned | The .conf file grammar, derived from upstream's parser. |
| `cli.md` | 9 | planned | Scope ledger: subcommands and flags. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `three-sources-and-precedence.md` | 9 | planned | Environment, file, database. The precedence rule, and why in-database config exists at all. |
| `reloadable-versus-restart.md` | 9 | planned | Which settings can change under a running server, and what makes the others structural. |
