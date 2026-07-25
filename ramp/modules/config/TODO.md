# TODO — config

Phase 9. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same
commit.

Largely delegable — the most mechanical phase. **Not** the precedence rule or the `.conf`
grammar.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 8 green: upstream's JWT io tests pass; phase 6's claims are real
- [ ] `probe run --all` green for phases 0–8

## Predict

- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 1–3, committed before reading
      `Config.hs`
      — *accept:* question 1 states an explicit order

## Scope collection

- [ ] `grep -rn 'TODO(phase 9)'` across `pyrest/` and `probe/`, collected into a list
      — *accept:* every marker becomes a row in `reference/options.md`
- [ ] Note the JSPath overlap flagged by phase 8
      — *accept:* the plan is to *finish* phase 8's parser, not add a second

## The options ledger — before implementation

- [ ] Every option upstream accepts, enumerated from `Config.hs` **and**
      [`docs/references/configuration.rst`](../../../docs/references/configuration.rst)
      — *accept:* the two lists are reconciled; any option in one and not the other is a
        candidate doc bug, recorded
- [ ] Each row carries: sources accepted, default, reloadable-or-restart, port status
      — *accept:* the reloadable column is complete, because phase 10 depends on it

## Small modules first

- [ ] `pg_version.py` — version type, comparison, minimum gate
- [ ] `version.py` — `pretty_version`, `docs_version`
      — *accept:* `postgrest --version` matches the binary's format
- [ ] `jspath.py` — **finish** phase 8's parser; delete any duplicate
      — *accept:* phase 8's role-claim tests pass against the completed version; only one
        JSPath implementation exists in the tree
- [ ] `proxy.py` — proxy URI parsing and validation
      — *accept:* phase 7's OpenAPI cases re-run and still pass

## __init__.py — env and file

- [ ] `AppConfig` with every option from the ledger
      — *accept:* the ledger and the dataclass agree, checked mechanically
- [ ] Env var names derived mechanically from option names
      — *accept:* **not** a hand-maintained mapping; a test derives and checks several
- [ ] `.conf` parser matching `configurator-pg`'s grammar
      — *accept:* every fixture in [`test/io/configs/`](../../../test/io/configs/) parses;
        string escaping, comments, and nesting all tested
- [ ] List-valued options with their separator rules (`db-schemas`,
      `db-extra-search-path`)
- [ ] `db-uri` as a connection string, as a URI, and from a file
- [ ] Invalid values produce upstream's error text
      — *accept:* message text compared, not just failure

## Precedence — not delegable

- [ ] The precedence rule, exactly as upstream defines it
      — *accept:* a test sets one option in all three sources and asserts the winner;
        a comment cites the source line that defines the rule

## database.py

- [ ] In-DB config from role settings
- [ ] PG version query, and the minimum-version gate refusing to start
- [ ] Role settings query
      — *accept:* a setting moved into the database takes effect, tested end to end

## cli.py — four commands

- [ ] `run` (default)
- [ ] `--dump-config`
- [ ] `--dump-schema` — already used in phase 2, now properly wired
- [ ] `--ready` as a **client** command via `runtime/client.py`
      — *accept:* it queries a running server rather than starting one; the
        `Run`/`Client` split from [`CLI.hs`](../../../src/PostgREST/CLI.hs) is preserved
- [ ] Ledger rows in `reference/cli.md` for every command and flag

## Remove the hardcoding

- [ ] Every `TODO(phase 9)` replaced with real config, markers deleted
      — *accept:* `grep -rn 'TODO(phase 9)' ../pyrest ../probe` returns nothing
- [ ] `probe run --all` green afterwards
      — *accept:* this is where an earlier phase quietly relying on a hardcoded value
        breaks; the full corpus is the check, not just phase 9's

## Verify — the phase gate

- [ ] `--dump-config` byte-identical after normalization for **every** config in
      `test/io/configs/`
- [ ] `probe run corpus/phase-9/` green
- [ ] Upstream's config io tests pass against the port
- [ ] `probe run --all` green for phases 0–8
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/three-sources-and-precedence.md` — with `In PostgREST`
- [ ] `explanation/reloadable-versus-restart.md` — **phase 10 requires this**
- [ ] `reference/options.md` — **the big ledger**, exhaustive
- [ ] `reference/conf-grammar.md` — derived from upstream's parser
- [ ] `reference/cli.md` — **ledger** of commands and flags
- [ ] `how-to/configure-from-the-database.md`
- [ ] `tutorials/make-one-setting-fight-itself.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
