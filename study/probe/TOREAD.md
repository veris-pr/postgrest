# TOREAD — probe

The reading slice for Phase 0. Read only what the current stage needs.

---

## Before you start

**From [`../READING.md`](../READING.md):**
- *Level 6 — Testing culture*: John Hughes, *Testing the Hard Stuff and Staying
  Sane* (the talk, ~45 min). Watch it before writing a line of harness. It is the
  argument for everything this module does.

**From this repository:**
- [`../README.md`](../README.md) — the doctrine and the verdict table.
- [`../PLAN.md §1 and §3`](../PLAN.md) — the study loop and the verification
  design.

---

## Before stage 1 — getting the oracles running

**From this repository:**
- [`DEVELOPMENT.md`](../../DEVELOPMENT.md) — the build sections. It is 34 KB;
  read the build and test-running parts, skip the rest for now. You will come
  back to it in Phase 12.
- [`compose.dev.yaml`](../../compose.dev.yaml) — especially the `io-init`
  comments, which explain the `Postgrest_Test_Authenticator` role and why the
  wrong fixtures produce spurious failures.
- [`test/io/README`-adjacent files](../../test/io/) — skim `conftest.py` and
  `config.py` to see how upstream parameterizes a server.

**External:**
- postgrest.org — the tutorial only. You need enough of the user-facing API to
  form requests. Do not read the reference sections yet; that is Phase 3+ and
  reading it now will contaminate your early predictions.

---

## Before stage 2 — tracing

**From [`../READING.md`](../READING.md):**
- *Level 1 — PostgreSQL*: the manual's logging configuration section —
  `log_statement`, `log_line_prefix`, `log_min_duration_statement`. Short.

**External:**
- PostgreSQL manual: *Error Reporting and Logging*. Read what each
  `log_line_prefix` escape does; you will choose them deliberately.

---

## Before stage 3 — the adapter

**From this repository — read these as source, not as documentation:**
- [`test/io/postgrest.py`](../../test/io/postgrest.py) — how upstream launches
  the binary, waits for readiness, and tears it down. **Reuse this logic.**
- [`test/io/util.py`](../../test/io/util.py) — helper patterns.
- [`scripts/`](../../scripts/) — an earlier differential battery lives here from
  a previous effort on this branch. Read it for the shape of the problem; it
  predates this design and is not authoritative.

---

## Before stage 4 — normalization

**From [`../READING.md`](../READING.md):**
- *Level 6*: Hypothesis documentation, the strategies chapter — you will want
  property tests for the normalizers, not just examples.

**Nothing else.** This stage is short on reading and long on discipline.

---

## Before stage 8 — seeding the corpus

**From [`../READING.md`](../READING.md):**
- *Level 2 — HTTP*: RFC 9110 §15 (status codes). Enough to make your early
  predictions specific rather than vague.

**Deliberately not yet:**
- Do **not** read `src/PostgREST/*.hs`. Not one file. Phase 0's predictions are
  supposed to be made in ignorance — they are the baseline that every later phase
  is measured against, and they are the only chance you get to record what you
  believed before you knew anything. Reading ahead destroys a measurement you
  cannot retake.

---

## Docs you will write

From [`TODO.md`](TODO.md), in [`../docs/probe/`](../docs/probe/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `predict-then-check.md` | explanation | The method's justification. Every later phase leans on it — write it while the reasoning is fresh |
| `verdicts.md` | reference | Scope ledger: all five verdicts, each with its next action |
| `normalization-rules.md` | reference | Scope ledger: every rule and why that field is volatile |
| `add-a-prediction.md` | how-to | The procedure end to end, followable from a clean checkout |

**These become required reading for every later module.** `TOREAD.md` in
`modules/schemacache/` and onward all point back at `predict-then-check.md` —
that is the compounding loop: what you write now is the curriculum later.
