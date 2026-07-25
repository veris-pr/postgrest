# TODO — probe

Order mirrors [`HOWTO.md`](HOWTO.md). Items tagged `[delegable]` may be handed to
[`../KICKSTART.md`](../KICKSTART.md); everything else is yours.

**Nothing in this module is delegable except corpus scaffolding.** You must trust
this harness, and trust requires having built it.

## Phase 0 — oracles

- [ ] Bring up `db` and load io fixtures via `io-init`. *Accept:* `psql` shows
      the fixture tables and the `Postgrest_Test_Authenticator` role exists.
- [ ] Build the Haskell `postgrest` binary from this checkout per
      [`DEVELOPMENT.md`](../../DEVELOPMENT.md). *Accept:* `postgrest --version`
      runs and reports a version matching the checkout.
- [ ] Serve the fixture DB and get JSON from `curl` by hand. *Accept:*
      `curl 'localhost:3000/projects?select=id'` returns rows.
- [ ] Write down, before automating: the exact config you used and why.
      *Accept:* a `probe/config/` entry, not a shell-history command.

## Phase 0 — tracing

- [ ] Enable `log_statement = all` with a PID + millisecond `log_line_prefix`.
      *Accept:* one request's log lines are identifiable by hand.
- [ ] Set `db-pool = 1` and `db-prepared-statements = false` in the probe config;
      record both in the case format. *Accept:* repeated identical requests
      produce identical traces.
- [ ] By hand, annotate the full log output of one `GET`: name every statement.
      *Accept:* you can say what each line is for. Expect a surprise here.

## Phase 0 — harness

- [ ] `adapter.py`: binary oracle behind a `(status, headers, body, sql)`
      interface, reusing [`test/io/postgrest.py`](../../test/io/postgrest.py)'s
      launch/readiness logic. *Accept:* identical results on repeat runs.
- [ ] `adapter.py`: upstream-suite oracle for cases that map to an existing
      assertion. *Accept:* at least one case scored against both oracles.
- [ ] **Tests first**, then `normalize.py`: one function + one test per volatile
      field (Date, Server, timestamps, PIDs, EXPLAIN costs, SQL whitespace).
      *Accept:* every function has a test using a real captured sample; every
      rule has a comment saying why the field is volatile.
- [ ] `casefile.py`: read/write the case format including `confidence` and
      `notes`. *Accept:* you can hand-write a valid case in under a minute.
- [ ] `verdict.py`: field-level comparison producing the five verdicts.
      *Accept:* verdicts are per-field, not one boolean.
- [ ] Prove the harness fails correctly: break a prediction → `DIVERGENT`;
      delete one → `NOT-PREDICTED`; stop the server → `ERROR`. *Accept:* all
      three demonstrated, ideally as tests.
- [ ] `runner.py trace` — response and SQL side by side. *Accept:* a two-level
      embed visibly shows the `LATERAL` join.
- [ ] `runner.py run --phase N`, `record`, `diff`, `quarantine`. *Accept:* each
      does one thing; `record` refuses to run without an existing prediction.

## Phase 0 — corpus

- [ ] `[delegable]` Scaffold 10–20 phase-0 request files: plain read, filtered
      read, one-level embed, mutation with `tx=rollback`, RPC, 404, malformed
      query string, bad JWT. *Accept:* requests only — **no predictions**.
- [ ] Write your own prediction for every one of them, before running anything.
      *Accept:* every case has a prediction, a confidence, and a note explaining
      the reasoning. **Not delegable, ever.**
- [ ] Run them. Record verdicts. *Accept:* a mixed verdict table. If everything
      passes, the cases are too easy — add harder ones and re-predict.
- [ ] For each `DIVERGENT`: write down what you believed and why, before
      investigating. *Accept:* a note per divergence in the case file.
- [ ] `[delegable]` `corpus/MANIFEST.md` — every case, its origin, its owning
      phase, its status. *Accept:* a scope ledger; no case missing.
- [ ] `corpus/quarantine/README.md` explaining what lands there and the upstream
      reporting procedure. *Accept:* links to
      [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

## Phase 0 — docs

- [ ] `docs/probe/explanation/predict-then-check.md` — why prediction precedes
      reading, and what it measures that reading does not. *Accept:* ends with an
      "In PostgREST" section. **Not delegable.**
- [ ] `docs/probe/reference/verdicts.md` — scope ledger of all five verdicts,
      with the action each implies. *Accept:* every verdict has a next action.
- [ ] `docs/probe/how-to/add-a-prediction.md` — the procedure, end to end.
      *Accept:* someone else could follow it from a clean checkout.
- [ ] `docs/probe/reference/normalization-rules.md` — every rule and the reason
      that field is volatile. *Accept:* scope ledger; no unexplained rule.

## Ongoing (every later phase)

- [ ] Add that phase's corpus directory with its own `HOWTO.md` stating which
      cases belong there.
- [ ] Re-run all earlier phases' cases at each phase boundary. *Accept:* no new
      `DIVERGENT` from a case that used to pass — if there is one, upstream moved
      and you have a diff worth reading.
