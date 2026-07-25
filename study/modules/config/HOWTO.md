# HOWTO — study configuration

Phase 9. The experiments are cheap and the surprises are operational — this is
the phase that makes you useful at *running* PostgREST, not just reasoning about
it.

---

## 1. Predict precedence and reloadability

Before reading:

1. Set the same option in all three sources with different values. Which wins?
   Write the full precedence order.
2. For fifteen options of your choosing, predict: reloadable, or restart
   required?
3. Predict which options *cannot* come from the database, and why.

**Commit before reading.** Question 3 is the interesting one — it has a
structural answer, not a list-of-exceptions answer.

---

## 2. Read `CLI.hs` first — 144 lines

The command-line contract, and it gives you `dump-config` and `dump-schema`,
which are the best introspection tools in the study.

**Verify:** you can run every subcommand and say what each is for.

---

## 3. Read the `AppConfig` record

The full option surface in one declaration. Read it as a catalogue.

**Verify:** you can group the options into families — connection, pool, JWT,
OpenAPI, logging, admin, behaviour.

---

## 4. Learn the `.conf` grammar from the corpus

[`test/io/configs/`](../../../test/io/configs/) is upstream's own grammar corpus.
Read the files, then find the parser.

**Verify:** you can write a configuration file exercising every syntactic
feature — comments, quoting, types, and any interpolation the format supports.

**Gotcha:** do not assume INI or TOML semantics. Check quoting and comment rules
against the corpus specifically; the differences are exactly the kind of thing
that produces confusing production failures.

---

## 5. Test precedence empirically

Set one option in two sources, then three. Verify against your prediction using
`dump-config`.

**Verify:** the precedence order, stated unaided and confirmed.

**Gotcha:** `dump-config` shows the *merged* result, which makes this experiment
trivially observable. That is exactly what it is for.

---

## 6. Study in-database configuration and its bootstrap boundary

[`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs).

1. Set an option in the database.
2. `NOTIFY` to reload.
3. Confirm with `dump-config`.
4. Then find an option that *cannot* be set this way and explain why.

**Verify:** you can state the bootstrap boundary as a rule rather than a list.

---

## 7. Probe validation failures

Invalid values, invalid combinations, a malformed connection string in each of
its two forms.

**Verify:** each produces a clear error; add each to your Phase 7 code ledger if
it introduces a code you had not seen.

---

## 8. Read `Proxy.hs` and `PgVersion.hs`

117 lines together. `PgVersion.hs` closes a Phase 2 open question about
version-gated catalog queries.

---

## 9. Document

- `three-sources-and-precedence.md` — the merge rules and the bootstrap boundary.
- `options.md` — scope ledger of every option: source, default, reloadable,
  validation.
- `reloadable-vs-restart.md` — the split and the architectural reason for it.

---

## Done when

- You state the precedence rules unaided and have verified them.
- You predict `dump-config` output for a given environment and diff clean.
- You explain which options cannot come from the database, as a rule.
- You can write a `.conf` file exercising every syntactic feature.
- Every option appears in the ledger with its reloadability.

---

## Gotchas

- **`dump-config` formatting is asserted byte-for-byte** upstream. If you
  document the format, get it exactly right.
- **Some options are secrets** — the JWT secret, the connection string. Check
  whether `dump-config` redacts them, and note the answer; it matters
  operationally.
- **Reload is not atomic across sources.** Work out what happens if a reload
  fails partway.
- **Connection strings have two forms.** Test both.
- **The io config corpus is the real grammar spec.** More reliable than any prose
  description, including the official documentation.
