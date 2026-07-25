# Corpus manifest — scope ledger

Every case in the corpus, where it came from, and which phase owns it. This is a
**scope ledger**: a case that exists but is not listed here is a gap, and a
listed case that no longer exists is a stale row. Neither is acceptable.

Keep it updated in the same commit as the case.

---

## Columns

| Column | Meaning |
|---|---|
| **Case** | path under `corpus/` |
| **Phase** | which phase owns it |
| **Origin** | `own` (you wrote it) · `upstream-io` · `upstream-spec` · `divergence` (kept from a wrong prediction) · `quarantine` |
| **Predicted** | `yes` / `no` — a case with `no` has never been scored and is `NOT-PREDICTED` by construction |
| **Status** | `PASS` · `DIVERGENT` · `NOT-PREDICTED` · `ORACLE-DISAGREEMENT` · `ERROR` at last run |
| **Config** | non-default settings, especially `db-pool` and `db-prepared-statements` |

---

## Cases

| Case | Phase | Origin | Predicted | Status | Config |
|---|---|---|---|---|---|
| *(none yet — Phase 0 seeds this)* | | | | | |

---

## Rules for cases lifted from upstream suites

Cases may be adapted from [`test/io/`](../../../test/io/) and
[`test/spec/`](../../../test/spec/), with two constraints:

1. **Behavioural intent only.** Port what the assertion says about *observable
   behaviour*. Never port a test of PostgREST's implementation mechanics —
   internal counters, prepared-statement accounting, GHC runtime details. Those
   tell you about the implementation you are not writing.
2. **Attribution is required.** Origin column, plus a comment in the case file
   naming the upstream file and test. When upstream changes an assertion you need
   to be able to find your copy.

An upstream case still needs **your own prediction** written before it runs.
Copying upstream's expectation into the prediction field defeats the entire
method — that is transcription, and it will report `PASS` while measuring
nothing.

---

## Deliberately excluded

Record what is *not* covered, with the reason. A corpus with silent gaps reads as
comprehensive.

| Area | Reason |
|---|---|
| PostgreSQL read-replica behaviour | Upstream Nix-harness infrastructure not run here |
| GHC RTS metrics | No study value; implementation-internal |
| Load and performance characteristics | Out of scope — this study is about behaviour, not throughput |
| Anything requiring a real credential | Never in the corpus, in any form |
