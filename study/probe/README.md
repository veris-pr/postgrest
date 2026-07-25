# probe — the verification harness

**Covers:** *(no PostgREST counterpart — this is the instrument)*
**Phase:** 0

Everything in this study rests on one question being cheap to answer: *is what I
believe about PostgREST actually true?* `probe` makes that question cost seconds.

It is built first, before any study, for the same reason a lab calibrates
instruments before running experiments: an instrument you do not trust produces
observations you cannot use.

---

## What it does

```
   your prediction file                 the real world
   ┌─────────────────────┐              ┌──────────────────────────┐
   │ request:  GET /...  │              │  postgrest (Haskell)     │
   │ status:   200       │              │        │                 │
   │ headers:  {...}     │              │        ▼                 │
   │ body:     [...]     │              │  PostgreSQL              │
   │ sql:      SELECT... │              │  log_statement = all     │
   └──────────┬──────────┘              └───────────┬──────────────┘
              │                                     │
              │            ┌───────────┐            │
              └───────────▶│ normalize │◀───────────┘
                           └─────┬─────┘
                                 ▼
                          ┌─────────────┐
                          │   verdict   │
                          └─────────────┘
     PASS · DIVERGENT · NOT-PREDICTED · ORACLE-DISAGREEMENT · ERROR
```

The second input — **the SQL PostgreSQL actually received** — is what makes this
a study instrument rather than an HTTP test client. Predicting a JSON response
tests whether you know the API. Predicting the emitted SQL tests whether you know
the *implementation*, which is the thing being studied.

---

## The two oracles

| Oracle | What it gives you | What it cannot tell you |
|---|---|---|
| The `postgrest` binary built from [`src/`](../../src/) | Behavioural truth. What the code *does*. | What the code is *supposed* to do |
| Upstream [`test/io/`](../../test/io/) + [`test/spec/`](../../test/spec/) | Stated intent, as assertions. Often clearer than the implementation. | Whether the current build still honours it |

Having two matters. When they agree, a `PASS` means something. When they
disagree, you have found a genuine finding — a bug, a regression, or a stale
test — and that is an upstream contribution, not a defect in your understanding.
See [`../HOWTO.md §5`](../HOWTO.md).

---

## The verdicts

Never collapse these. Each means something different and each has a different
next action.

| Verdict | Meaning | What you do |
|---|---|---|
| `PASS` | Prediction matched reality. | Nothing. Move on. Too many of these in a row means your predictions are too easy. |
| `DIVERGENT` | Prediction was wrong. | **The valuable outcome.** Run the surprise protocol ([`../HOWTO.md §4`](../HOWTO.md)). |
| `NOT-PREDICTED` | No prediction exists for this case yet. | Honest. Not a skip, not a pass, not a failure. It is a to-do. |
| `ORACLE-DISAGREEMENT` | The binary and the upstream assertion conflict. | Quarantine, minimize, file upstream. Not your bug. |
| `ERROR` | The harness itself failed — server down, fixture missing, trace unparseable. | Fix the harness. **Never** adjust the expectation to make an `ERROR` go away. |

The taxonomy exists so that "I haven't looked at this yet" can never be silently
counted as "this works". That single distinction is most of the honesty in this
method.

---

## Planned files

| File | Role | Notes |
|---|---|---|
| `runner.py` | CLI: `run`, `trace`, `record`, `diff`, `quarantine` | The only entry point |
| `adapter.py` | Both oracles behind one interface | Launching the binary mirrors [`test/io/postgrest.py`](../../test/io/postgrest.py) — read it, don't reinvent it |
| `trace.py` | Correlate PostgreSQL log statements to the request that caused them | The hard part; see *parity traps* below |
| `normalize.py` | Pure functions stripping volatile fields | **Every function here gets a unit test.** Non-negotiable |
| `verdict.py` | The five verdicts and the comparison | Comparison logic is dumb on purpose; the intelligence is in `normalize.py` |
| `casefile.py` | Prediction/case file format (read + write) | YAML or TOML — one file per case, human-editable |
| `corpus/phase-N/` | Cases owned by each phase | One directory per phase, 0–11 |
| `corpus/quarantine/` | Oracle disagreements | Each with a link to the upstream issue |
| `corpus/MANIFEST.md` | Scope ledger of every case | Where it came from, which phase owns it |

---

## Key concepts

**A case is a prediction, not a test.** The file records what *you* expected,
written before you read the source. It is evidence about your understanding, and
its value comes entirely from being written at the right time. A case authored
after reading the implementation is a transcription and its verdict means
nothing.

**Normalization must be pure.** No I/O, no clock, no globals — a function from
observed output to comparable output. Volatile fields to strip: `Date` and
`Server` headers, timestamps in log lines, connection and backend PIDs, `EXPLAIN`
costs and timings, `Server-Timing` values, and any `nonce`/`jti` in tokens.

**Recording is a separate, explicit act.** `probe record` writes observed
behaviour into a case file, and it is only ever run *after* your own prediction
has been made and scored. There is no path where the harness silently fills in
an expectation for you.

---

## Parity traps

Things that will cost you a day if nobody warns you:

- **Normalization bugs look exactly like real divergences.** This is the single
  most expensive trap here. When something diverges in a field that *smells*
  volatile, check `normalize.py` before you conclude anything about PostgREST.
- **Statement correlation is genuinely hard.** With a connection pool, log lines
  from concurrent requests interleave. Force `db-pool = 1` in the probe
  configuration and run cases serially. Do not build clever correlation logic —
  make the concurrency go away instead.
- **`log_statement = all` does not show parameter values by default.** You need
  `log_min_duration_statement` or the `auto_explain` module, or you will see
  `$1` placeholders and mistake them for missing values. Decide which you want
  and document it — the placeholders are often what you *want* to see, since they
  demonstrate parameterization.
- **PostgREST prepares statements.** A repeated request may log a `PREPARE`/
  `EXECUTE` pair or nothing new at all. Your first "the SQL disappeared" bug is
  this. `db-prepared-statements = false` in the probe config makes traces
  readable — but note that this itself changes behaviour, so record the setting
  in every case file.
- **The io suite needs its own fixtures** plus the `Postgrest_Test_Authenticator`
  role, which no fixture creates. See [`compose.dev.yaml`](../../compose.dev.yaml).
  Using the wrong fixture set produces dozens of spurious failures that look like
  real findings.
- **Empty bodies and `204` responses** compare differently from `null` bodies. Be
  explicit in the case format about the difference between "absent" and "empty",
  or you will chase ghosts.

---

## Docs

[`../docs/probe/`](../docs/probe/) — the Diátaxis tree for this module.
