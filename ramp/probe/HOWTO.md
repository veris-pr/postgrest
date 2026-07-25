# HOWTO — build the harness

Phase 0. Build this before any engine code. Design: [`README.md`](README.md).

**Do not delegate this phase.** You will trust this instrument for the rest of the
project, and an instrument you did not build is an instrument you cannot debug at
the moment you most need to.

---

## Order, with reasons

**1. Get the real binary running first.** Before writing a line of harness code.

```bash
nix-shell --run postgrest-test-io
```

If that does not pass on a clean checkout, stop — you have no oracle, so there is
no project yet. Fix this first. Expect it to take a while the first time; Nix
builds a lot.

*Why first:* everything below assumes a working oracle. Discovering at step 5 that
the binary will not build wastes all of steps 1 through 4.

**2. Read [`test/io/postgrest.py`](../../test/io/postgrest.py) properly.** All of
it. It solves problems you have not thought of yet: waiting for readiness rather
than sleeping, unix-socket sessions, cleaning up a process that has already died,
per-process coverage files. Then read
[`test/io/conftest.py`](../../test/io/conftest.py) for the fixture set and
[`test/io/config.py`](../../test/io/config.py) for how the binary is located.

*Why second:* the next step is copying this. Inventing your own launcher and then
discovering upstream's edge cases one production bug at a time is the expensive
path.

**3. `adapter.py` — subjects behind one interface.** A `Subject` protocol with
`start`, `request`, `stop`, and a `name`. Two implementations: `BinarySubject`
(the real `postgrest`) and `PyrestSubject` (the port). Copy upstream's
readiness-waiting logic; do not sleep and hope.

*Depends on:* step 2. *Blocks:* everything else.

**4. `normalize.py` — pure functions, tests first.** One function per concern from
the table in [`README.md`](README.md). Write the test before the function; the test
*is* the specification of what counts as a legitimate difference.

*Why before the runner:* the runner consumes these. More importantly, writing them
under test is the only way you will trust them later, and you will spend hours
suspecting them regardless.

**5. `verdict.py` — the five verdicts.** An enum plus the comparison logic that
produces one. Handle `NOT-IMPLEMENTED` explicitly: the port raising
`NotImplementedError` is a *result*, not an exception to propagate.

*Gotcha:* it is tempting to fold `ERROR` into `DIVERGENT` — resist. A harness that
cannot distinguish "the port is wrong" from "I am broken" cannot be trusted to
report either.

**6. `corpus.py` — load and validate case files.** Validate on load and fail loudly
on a malformed case. A silently-skipped malformed case is invisible for months.

**7. `trace.py` — correlate SQL to requests.** Turn on `log_statement = 'all'` and
set `log_line_prefix` to include the pid, then read the log and attribute
statements to the request that produced them. Simplest workable approach: one
connection per request, so pid attribution is unambiguous — note in the code that
this is why, or someone will later "optimize" it into a pool and break tracing.

*This is the highest-value piece in the harness.* Seeing a response next to its
SQL is what makes phase 5 possible.

**8. `runner.py` — the CLI.** `run`, `trace`, `record`, `quarantine`. Keep the
output narrow enough to read at a glance: one line per case, verdict first.

**9. `corpus/phase-0/` — the cases that test the harness.** At minimum:

- a case whose `expected` is deliberately wrong → must report `DIVERGENT`
- a case hitting an unbuilt endpoint → must report `NOT-IMPLEMENTED`
- a case where the only difference is the `Date` header → must report `PASS`
- a case where the port is not running at all → must report `ERROR`, not
  `DIVERGENT`

**10. `corpus/MANIFEST.md`** — start the ledger now, while it is empty and easy.

---

## Done when

- [ ] `nix-shell --run postgrest-test-io` passes on a clean checkout
- [ ] `probe run corpus/phase-0/` runs and prints one line per case
- [ ] **the deliberately-wrong case reports `DIVERGENT`** — the harness is proven
      able to fail, which is the single most important criterion in this phase
- [ ] the unbuilt-endpoint case reports `NOT-IMPLEMENTED`, not `ERROR`, not a skip
- [ ] the port-not-running case reports `ERROR`, not `DIVERGENT`
- [ ] the Date-only case reports `PASS`
- [ ] `probe trace` prints a response and the SQL that produced it, side by side
- [ ] every function in `normalize.py` has a unit test; `pytest tests/probe` green
- [ ] `probe record` writes `expected:` and refuses to overwrite `predicted:`
- [ ] `ruff check` and `mypy --strict probe` clean
- [ ] docs: `docs/probe/` — `explanation/predict-then-check.md`,
      `reference/verdicts.md` (ledger), `how-to/add-a-case.md`

---

## Gotchas that will cost you a day each

**The Nix build is slow the first time.** Start it before you need it. Do not
conclude it is broken because it has been going twenty minutes.

**`shutil.which` caches nothing but `PATH` order matters.** Getting the port's
console script ahead of the real binary — and being *sure* which one you just
tested — is fiddly. Have the adapter log the absolute path of the binary it
launched, every run, and print it in `probe trace` output. You will otherwise
spend an afternoon debugging a divergence between the binary and itself.

**Postgres log timing is not synchronous with the response.** The response can
arrive before the statement is flushed to the log. Poll for the expected statement
with a timeout rather than reading once.

**Two servers, one database, shared state.** If both subjects run against the same
database simultaneously and either writes, they interfere. Run them sequentially
against a reset fixture, or give each its own database. Decide now and write the
decision down; discovering it during phase 6 looks exactly like a transaction bug.

**`Content-Length` after normalization.** Normalizing the body changes its length.
Derive `Content-Length` from the normalized body or drop it — comparing the raw
value against a normalized body produces a permanent false divergence.

**Upstream's fixtures are large.** [`test/io/fixtures/`](../../test/io/fixtures/)
and [`test/spec/fixtures/`](../../test/spec/fixtures/) exist and are what upstream
tests against. Reuse them rather than making your own; matching upstream's fixture
data is a prerequisite for comparing against upstream's expectations.

**Do not build a web UI for the output.** It is a genuinely appealing distraction
at exactly the moment you have no engine code. Verdict lines on stdout are enough.
