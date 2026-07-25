# HOWTO — build the probe harness

Phase 0. Build order, with the dependency reasons stated. This is the one
module you build rather than study.

**Scope discipline:** this harness serves a study, not a product. It should stay
small enough to read in one sitting. Every feature you add is a feature you must
trust; a harness you have stopped fully understanding is worse than no harness.

---

## 1. Get both oracles running

**Before anything else**, because every later step needs something to observe.

1. Bring up the database and load the io fixtures:

   ```bash
   docker compose -f compose.yaml -f compose.dev.yaml up -d db
   ```

   ```bash
   docker compose -f compose.yaml -f compose.dev.yaml run --rm io-init
   ```

2. Build the Haskell binary from this checkout. Follow
   [`../../DEVELOPMENT.md`](../../DEVELOPMENT.md) — Nix or Stack, whichever
   works on your machine first. Do not fight this; if it takes an afternoon,
   that is normal, and it is the same build Phase 12 needs.
3. Hit it by hand once with `curl`. Confirm you get JSON back before automating
   anything.

**Verify:** `curl 'localhost:3000/projects?select=id'` returns rows.

**Gotcha:** the fixture database and the io-suite database are not the same
thing. `io-init` loads the io suite's own fixtures *and* creates the
`Postgrest_Test_Authenticator` role that `schema.sql` references but no fixture
creates. Skipping it produces failures that look like real findings for hours.

---

## 2. Turn on SQL tracing

Before `adapter.py`, because the trace format determines what the adapter has to
capture.

1. Set `log_statement = all` and a `log_line_prefix` that includes the backend
   PID and a timestamp with milliseconds.
2. Set `db-pool = 1` and `db-prepared-statements = false` in the probe's
   PostgREST configuration. Both make traces legible; both change behaviour
   slightly, so **record them in every case file** rather than treating them as
   invisible.
3. Make one request. Read the raw log by hand. Learn what a single request looks
   like before you write a parser for it.

**Verify:** you can point at the exact log lines produced by one `GET`, and say
what each one is (the `SET LOCAL` calls, the main query, the transaction
boundaries).

**Gotcha:** PostgREST issues more statements per request than you expect — role
setting, GUCs, the query, and possibly a schema-cache reload. Predicting *how
many* is itself a good Phase 6 exercise.

---

## 3. `adapter.py` — both oracles behind one interface

Now that you know what to capture.

One interface: given a request, return `(status, headers, body, sql_statements)`.
Two implementations: the binary, and — where a case corresponds to one — the
upstream suite's assertion.

**Read [`test/io/postgrest.py`](../../test/io/postgrest.py) first.** Upstream has
already solved launching the binary with a config, waiting for readiness, and
tearing it down. Reimplementing it is wasted effort and will be subtly wrong
about startup timing.

**Verify:** the adapter returns the same thing for the same request twice.
Non-determinism here poisons everything downstream — find it now.

---

## 4. `normalize.py` — pure, and tested first

**Write the tests before the functions.** This module is the one place a bug is
maximally expensive: it manufactures fake divergences and hides real ones, and
in both cases it sends you to read the wrong Haskell for a day.

Each volatile field gets its own small function with its own test:

- `Date` and `Server` headers
- timestamps and durations in log lines and `Server-Timing`
- backend PIDs and connection identifiers
- `EXPLAIN` costs and row estimates
- whitespace in SQL (decide your policy explicitly and write it down: collapsing
  whitespace makes SQL comparison usable, but hides formatting differences that
  are occasionally meaningful)

**Rule:** no I/O, no clock, no globals. A pure function from observed to
comparable.

**Verify:** every function has a test with a real captured sample as input.

**Gotcha:** resist normalizing anything "just to make cases pass". Each
normalization rule discards information, and the rule that makes today's case
green is often the one that hides next month's real bug. Every rule needs a
one-line comment saying *why that field is volatile*.

---

## 5. `casefile.py` and the case format

The format is the interface between you and the harness. Get it right before
there are 200 case files to migrate.

One file per case, human-editable, containing:

```
name, phase, request (method/path/headers/body), config used,
prediction (status, headers, body, sql), confidence,
recorded (filled by `probe record`, never by hand),
notes (why you predicted what you did)
```

Two fields carry unusual weight:

- **`confidence`** — your own low/medium/high before running. A wrong prediction
  you were confident about points at a broken mental model; a wrong prediction
  you flagged as a guess is just a gap. These deserve very different follow-up.
- **`notes`** — the *reasoning* behind the prediction. When you are wrong, this
  is what tells you which belief to repair. Without it you fix the prediction and
  keep the faulty model.

**Verify:** you can write a case by hand in under a minute. If it is fussier than
that, you will stop writing them, and the method dies quietly.

---

## 6. `verdict.py`

Deliberately dumb: compare normalized prediction to normalized observation, field
by field, and classify. All the intelligence lives in `normalize.py`.

Field-level, not whole-object: "status matched, headers matched, SQL diverged" is
far more useful than a single boolean.

**Verify:** deliberately break one prediction and confirm `DIVERGENT`; delete a
prediction and confirm `NOT-PREDICTED`; stop the server and confirm `ERROR`, not
`DIVERGENT`. **Prove the harness fails correctly before trusting it to pass.**

---

## 7. `runner.py` — the CLI

`trace` first — it is the command you will use hundreds of times:

```bash
python -m probe trace 'GET /projects?select=id,clients(name)'
```

Response on the left, emitted SQL on the right. Then `run --phase N`,
`record --case X`, `diff --case X`, `quarantine --case X`.

**Verify:** `trace` on a two-level embedded read shows the `LATERAL` join. That
output is the single most instructive thing in the entire study — if it looks
right, the harness is doing its job.

---

## 8. Seed the corpus

Ten to twenty phase-0 cases covering: a plain read, a filtered read, a one-level
embed, a mutation with `Prefer: tx=rollback`, an RPC call, a 404, a malformed
query string, and a bad JWT.

Write your predictions **before** running any of them. Yes, even now, when you
know almost nothing about PostgREST's internals. Those early wrong predictions
are the baseline the whole study is measured against, and they are the only
chance you get to record what a beginner believed.

**Verify:** `probe run --phase 0` prints a verdict table with a mix of verdicts.
If everything passes, your cases are too easy — add harder ones.

---

## Done when

- `probe trace` shows response and SQL side by side.
- Every `normalize.py` function has a test.
- A deliberately wrong prediction reports `DIVERGENT`; a missing one reports
  `NOT-PREDICTED`; a dead server reports `ERROR`.
- 10–20 phase-0 cases exist, all with predictions written before observation.
- `corpus/MANIFEST.md` lists every case with its origin and owning phase.
- You can write a new case in under a minute.

---

## Gotchas that will cost you a day

- **Prepared statements make SQL vanish** from the trace on repeat requests.
  Disable them in the probe config, and record that you did.
- **Concurrent requests interleave** in the PostgreSQL log. `db-pool = 1` and
  serial execution. Do not write correlation logic.
- **Startup races.** Wait for `/ready` on the admin port, never `sleep`. Upstream
  already does this correctly in `test/io/postgrest.py`.
- **Mutations pollute the fixture database.** `Prefer: tx=rollback` on every
  mutation case, or your corpus becomes order-dependent and you will not notice
  until it fails mysteriously three weeks later.
- **Do not add a "update all expectations" command.** It is the single most
  tempting feature here and it would quietly convert this instrument into a
  transcription tool. If a case is wrong, fix that case, deliberately, one at a
  time.
