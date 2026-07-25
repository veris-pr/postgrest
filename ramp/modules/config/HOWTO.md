# HOWTO — config

Phase 9. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Largely delegable — this is the most mechanical phase in the project. The precedence rule
and the `.conf` grammar are not.

---

## 0. Predict

1. If an option is set in the environment, the `.conf` file, and the database, which
   wins? Write your order.
2. Name three settings that cannot change without a restart, and say why.
3. Why would a project let its configuration live in the database?

## 1. Collect every `TODO(phase 9)` in the codebase

Before reading `Config.hs`. This is the phase's actual scope, accumulated over eight
phases:

```bash
grep -rn 'TODO(phase 9)' ../pyrest ../probe
```

*Verify:* every one becomes a row in `reference/options.md`. This list plus upstream's
option set is the phase's work.

## 2. Build the options ledger first, exhaustively

Enumerate every option upstream accepts, from `Config.hs` and from
[`docs/references/configuration.rst`](../../../docs/references/configuration.rst). Every
one gets a row with its sources, default, reloadable-or-not, and port status — **before
implementation**.

*Gotcha:* the ledger is large. That is the point; an option missing from it reads as
unsupported when it is actually unimplemented, and phase 10 depends on the
reloadable column being right.

## 3. `pg_version.py`, `version.py`

Trivial, first, done.

## 4. `jspath.py` — finish, do not duplicate

Phase 8 built a minimum JSPath parser for the role claim. Finish it here and **delete any
duplicate.** Check that phase 8's tests still pass against the completed version.

## 5. `proxy.py`

Proxy URI parsing and validation. Phase 7's OpenAPI output consumes it, so re-run phase
7's OpenAPI cases after.

## 6. `__init__.py` — env and file

`AppConfig` with every option. Env var names **derived mechanically** from option names,
not hand-maintained.

Then the `.conf` parser. It is `configurator-pg`'s grammar — read the parser and the
fixtures in [`test/io/configs/`](../../../test/io/configs/) rather than assuming INI.

*Verify:* every fixture config in `test/io/configs/` parses, and `--dump-config` matches
the binary for each.

## 7. Precedence

Implement the rule exactly. Then test it with all three sources setting the same option.

*Verify:* the corpus case from `tutorials/make-one-setting-fight-itself.md`.

## 8. `database.py`

In-DB config from role settings, the PG version query, the role settings query.

*Verify:* a setting moved into the database takes effect; the minimum-version gate refuses
to start below it.

## 9. `cli.py` — all four commands

`run`, `--dump-config`, `--dump-schema`, `--ready`. Note that `--ready` is a *client*
command using `runtime/client.py`, not a server mode.

*Verify:* `--dump-config` byte-identical after normalization for every fixture config —
**the phase's gate.**

## 10. Remove the hardcoding

Go through §1's list and replace every hardcoded value with real config. Delete the
markers as you go.

*Verify:* `grep -rn 'TODO(phase 9)' ../pyrest` returns nothing, and `probe run --all` is
still green — this is the step where earlier phases break if they were quietly relying on
a hardcoded value.

## 11. Documentation

- `explanation/three-sources-and-precedence.md`
- `explanation/reloadable-versus-restart.md`
- `reference/options.md` — the big ledger
- `reference/conf-grammar.md`
- `reference/cli.md` — ledger
- `how-to/configure-from-the-database.md`
- `tutorials/make-one-setting-fight-itself.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 9:

- `--dump-config` byte-identical after normalization for **every** config in
  `test/io/configs/`
- precedence correct with all three sources setting one option
- the options ledger accounts for every option upstream accepts
- invalid values produce upstream's error text
- **no `TODO(phase 9)` markers remain**

## Gotchas worth a day each

**Build the ledger before implementing.** Otherwise you implement the options you happen
to notice and the ledger silently under-reports. This phase's whole value is
exhaustiveness.

**The `.conf` grammar is not INI.** It is `configurator-pg`'s. Assuming otherwise passes
the simple fixtures and fails the interesting ones.

**Derive env var names mechanically.** A hand-maintained mapping of ~60 options will drift,
and the drift is invisible until a specific option silently stops working.

**Removing the hardcoding breaks things.** Step 10 is where an earlier phase that quietly
depended on a hardcoded value fails. Run the full corpus, not just phase 9's.

**Do not build reload here.** Config that *can* reload is this phase; config that *does*
reload is phase 10. The line is easy to cross and it makes both phases harder.
