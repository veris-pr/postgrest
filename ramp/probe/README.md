# probe — the differential verification harness

**Ports:** [`test/io/`](../../test/io/) (its launching and fixture approach)
**Phase:** 0 — built before any engine code exists

The harness exists before the thing it verifies. Phase 0 builds this with
[`pyrest/`](../pyrest/) entirely stubbed, and phase 0 closes when a deliberately
wrong expectation reports `DIVERGENT` — that is, when the harness has been proven
able to fail.

Work order: [`HOWTO.md`](HOWTO.md) · Checklist: [`TODO.md`](TODO.md) ·
Reading: [`TOREAD.md`](TOREAD.md)

---

## Why this is unusually easy for this project

Most rebuild projects have to invent an oracle. This one has two, ready-made.

### Oracle 1 — the real binary

`postgrest` built from this checkout. Same database, same request, responses
diffed. It is not an approximation of the thing you are learning; it *is* the
thing you are learning.

### Oracle 2 — upstream's own black-box suite

[`test/io/`](../../test/io/) is 3,475 lines of Python across 123 test functions
that launch the server as a subprocess and assert over HTTP. And critically, in
[`test/io/config.py`](../../test/io/config.py):

```python
POSTGREST_BIN = shutil.which("postgrest")
```

The binary is resolved from `PATH`. The port's
[`pyproject.toml`](../pyproject.toml) exposes a `postgrest` console script.
Therefore:

```bash
PATH="$PWD/.venv/bin:$PATH" nix-shell --run postgrest-test-io
```

runs **upstream's entire acceptance suite against your port**, with zero changes
to upstream's code. Their test suite is your test suite. They wrote it before you
arrived and they maintain it for you.

This is the single most valuable fact about this project, and it is why phase 0's
adapter copies [`test/io/postgrest.py`](../../test/io/postgrest.py) rather than
inventing a launcher.

### Why the Haskell suite is not an oracle

[`test/spec/`](../../test/spec/) holds 1,264 examples in 15,486 lines of Haskell.
It cannot run against the port. Cases are ported selectively into
[`../tests/`](../tests/), for **behavioural intent only**, each logged in
[`corpus/MANIFEST.md`](corpus/MANIFEST.md). Tests asserting upstream's
implementation mechanics are never ported — porting them would constrain the port
to upstream's internals, which doctrine explicitly makes advisory only.

---

## Design

```
                    ┌──────────────────────┐
   corpus case  ───▶│      runner          │
   (request +       │  fan out to subjects │
    prediction)     └──────┬────────┬──────┘
                           │        │
              ┌────────────▼──┐  ┌──▼─────────────┐
              │ adapter:      │  │ adapter:       │
              │ real binary   │  │ pyrest port    │
              └────────┬──────┘  └──────┬─────────┘
                       │                │
                  (response,       (response,
                   pg log)          pg log)
                       │                │
                       └───────┬────────┘
                               ▼
                        ┌─────────────┐
                        │ normalize   │  pure, unit-tested
                        └──────┬──────┘
                               ▼
                        ┌─────────────┐
                        │  verdict    │  one of five
                        └──────┬──────┘
                               ▼
                    PASS / DIVERGENT / NOT-IMPLEMENTED
                    ORACLE-DISAGREEMENT / ERROR
```

### N-way, not two-way

The runner takes a list of subjects, not a pair. Today that is the binary and the
port; later it may include a recorded snapshot (for offline runs) or a second
upstream version (for checking upstream's own behaviour changes across releases).
Building it two-way and generalizing later is more work than building it N-way
now, so it is N-way from the start.

### Normalization is pure and tested

Every function in [`normalize.py`](normalize.py) takes a response and returns a
response. No I/O, no state.

This is not fussiness. **Normalization bugs masquerade as parity bugs**, and they
do it convincingly: you will spend hours on what looks like a Content-Range bug
before discovering it was a `Date` header. Because normalization decides what
counts as a difference, a bug here can also *hide* real divergence, which is
worse. Hence: pure functions, one per concern, each with its own unit test.

Known legitimate differences, each its own function:

| Concern | Rule |
|---|---|
| `Date` | drop |
| `Server-Timing` | drop values, keep which metrics are present |
| `Server` header | normalize the version substring |
| JSON body | compare parsed structures, not bytes — but keep array order, which is significant |
| Error `details`/`hint` | compare after collapsing whitespace |
| PG log statements | strip timestamps, pids, connection ids; keep SQL text exactly |
| `Content-Length` | derive from the normalized body, never compare raw |

Anything not on this list is a real difference until proven otherwise, and adding
to this list requires a comment naming why the difference is legitimate.

### Five verdicts

| Verdict | Meaning | Action |
|---|---|---|
| `PASS` | subjects agree after normalization | none |
| `DIVERGENT` | port differs from the binary | [divergence protocol](../HOWTO.md#the-divergence-protocol) |
| `NOT-IMPLEMENTED` | the port raised `NotImplementedError` | expected; the case is waiting for its phase |
| `ORACLE-DISAGREEMENT` | binary vs io-suite vs docs disagree | quarantine; possible upstream bug |
| `ERROR` | the harness itself failed | fix the harness before reading anything else |

`NOT-IMPLEMENTED` exists as a first-class verdict for one reason: **a skipped test
reads as a passing test at a glance.** That is how a rebuild silently stops being
verified. An unimplemented endpoint must be visible, countable, and distinct from
both a pass and a crash.

`ERROR` is likewise distinct from `DIVERGENT`. A harness that cannot tell "the
port is wrong" from "I am broken" cannot be trusted to say either.

### Expectations are recorded, never written

```bash
probe record corpus/phase-3/select-with-cast.yaml
```

captures the oracle's actual response into the case file. **Hand-written
expectations encode your assumptions**, and catching your assumptions is the
entire purpose of this apparatus. The one thing you write by hand is
`predicted:` — deliberately, before running anything, so the gap between
`predicted` and `expected` is preserved as the artifact it is.

---

## Case file format

```yaml
# corpus/phase-3/select-with-cast.yaml
phase: 3
description: A cast in select= applies to the output column, not the filter

request:
  method: GET
  path: /items
  query: "select=id::text,name"
  headers:
    Accept: application/json
  body: null

fixtures: default          # which test/io fixture database
config: defaultenv         # which test/io config

# YOU write this, before running anything.
predicted: |
  200, body [{"id":"1","name":"a"}] with id as a string.
  I expect the cast to appear in the SELECT list as id::text.

# `probe record` writes this. Never edit it by hand.
expected:
  status: 200
  headers:
    Content-Type: application/json; charset=utf-8
  body: null
  sql: null

# Filled in after a divergence, citing the source that settled it.
learned: |
  src/PostgREST/Query/SqlFragment.hs:NNN — the cast is emitted as
  CAST(x AS text) rather than x::text. My prediction had the right
  semantics and the wrong text, which SQL-text parity catches.

tier: behavioural          # behavioural | sql-text | internals
```

`tier` selects which parity gate applies — see [`../README.md`](../README.md).
From phase 5, read cases are `sql-text`.

---

## Corpus layout

```
corpus/
  MANIFEST.md          ledger of cases derived from upstream's suites
  phase-0/ … phase-12/ one directory per phase, each with a HOWTO
  quarantine/          oracle disagreements — candidate upstream bugs
```

Each `phase-N/HOWTO.md` states exactly what belongs in that directory. A case
needing behaviour from a later phase goes in the later phase's directory, not here
reporting `NOT-IMPLEMENTED` forever.

`phase-5/` will be the largest directory by a wide margin. That is intended, not
scope creep.

---

## Commands

```bash
probe run <case-or-dir>       # compare subjects, print verdicts
probe run --all               # entire corpus; run at every phase boundary
probe trace <case>            # response beside the exact SQL that produced it
probe record <case>           # capture oracle output into expected:
probe quarantine              # list oracle disagreements with both behaviours
```

`probe trace` is the one you will use most. Being able to see a response and its
SQL side by side in one command is what makes phase 5 tractable.

---

## What this harness does not do

- **No performance measurement.** Out of scope project-wide.
- **No fuzzing.** Property-based testing belongs in [`../tests/`](../tests/) with
  Hypothesis, where a shrinking failure is useful. The corpus is for named,
  permanent cases.
- **No coverage measurement of upstream.** Interesting, and a different project.
- **No mutation of the port to make a case pass.** Obvious, stated anyway,
  because at 2am in phase 5 it will not feel obvious.
