# TODO — observability

Phase 11, the last build phase. Order follows [`HOWTO.md`](HOWTO.md). One item = one
commit, test in the same commit.

Largely delegable. **Not** the log-versus-metric rule in §3 — that is the phase's insight.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 10 green: `NOTIFY` reload works and was predicted; admin endpoints match;
      upstream's reload and replica tests pass
- [ ] `probe run --all` green for phases 0–10

## Predict

- [ ] Guess how many distinct observations the server has, committed before looking
      — *accept:* compared against the real count; the gap noted in
        `explanation/one-vocabulary-two-sinks.md`
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–3

## Read and catalogue — before implementing

- [ ] Count the constructors in
      [`Observation.hs`](../../../src/PostgREST/Observation.hs) mechanically
      — *accept:* matches [`README.md`](README.md)'s 38; if not, upstream moved and the
        README is updated in this commit
- [ ] For each: what produces it, log/metric/both, at what level
      — *accept:* the full table exists in `reference/observations.md` **before** any sink
        is written

## observation.py — delegable

- [ ] All 38 as a frozen-dataclass union
      — *accept:* `match` over it is exhaustive under mypy, which is what makes both sinks
        provably complete
- [ ] The observer protocol — a callable taking an observation
      — *accept:* injected via `AppState`, never a module-level logger import

## The rule — not delegable

- [ ] State upstream's log-versus-metric rule in one or two sentences, from your §1 table
      — *accept:* written into `explanation/what-to-log-and-what-to-count.md` before either
        sink is implemented

## apache.py

- [ ] Apache common format
- [ ] Apache combined format
      — *accept:* exact field order; `-` for absent values; line-for-line match against the
        binary for the same request

## logger.py

- [ ] Observation → log line for every observation that is a log line
- [ ] Level filtering **at the sink**
      — *accept:* a test proves events are still produced when filtered out, so metrics do
        not depend on the log level
- [ ] Output stream matching upstream's choice, with line buffering from phase 1
      — *accept:* ordering is stable under interleaved output
- [ ] Timestamp normalization added to
      [`../../probe/normalize.py`](../../probe/normalize.py) as a tested function
      — *accept:* not a special case in the comparison code
- [ ] Log output compared at each configured level
      — *accept:* diffed against the binary per level

## metrics.py

- [ ] Pool collectors
- [ ] Schema cache collectors
- [ ] JWT cache collectors (hit, miss, eviction — from phase 8's SIEVE)
- [ ] Metric names and labels match the binary exactly
      — *accept:* `/metrics` compared name-by-name; a renamed metric is a parity failure,
        not a cosmetic one
- [ ] Anything `asyncpg` cannot expose is recorded as `out of scope` with a reason
      — *accept:* **no invented substitutes**; the ledger says what is lost
- [ ] `/metrics` served on the admin socket (phase 10 left the slot)

## Wire the observer through

- [ ] Every deferred observation point from phases 2, 6, 8, and 10 replaced with a real
      call
      — *accept:* `grep -rn 'TODO(phase 11)' ../pyrest ../probe` returns nothing
- [ ] `ResponseObs` carries the role, **including on failed requests**
      — *accept:* phase 1's role-before-error-path decision is exercised; a test asserts a
        failed request still logs a role
- [ ] `QueryObs` emitted where upstream emits it, including the double-emit path
      — *accept:* upstream's own comment
        ([`App.hs:232`](../../../src/PostgREST/App.hs)) calls this a refactoring debt;
        port the behaviour and record the debt in `In PostgREST`

## Server-Timing

- [ ] The five timings carry real values
      — *accept:* plausible values; normalized away in comparison but present

## The milestone

- [ ] Trace one observation from source line → log line → metric value
      — *accept:* written up concretely in `how-to/trace-an-event-to-a-metric.md`

## Verify

- [ ] `probe run corpus/phase-11/` green
- [ ] Upstream's [`test/observability/`](../../../test/observability/) intent is covered by
      ported tests where applicable
      — *accept:* logged in [`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md)
- [ ] `probe run --all` green for phases 0–10
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/one-vocabulary-two-sinks.md` — with `In PostgREST`
- [ ] `explanation/what-to-log-and-what-to-count.md` — the rule
- [ ] `reference/observations.md` — **ledger, all 38**, level, sink, port status
- [ ] `reference/metrics.md` — **ledger**, every metric, type, labels
- [ ] `reference/log-formats.md`
- [ ] `how-to/trace-an-event-to-a-metric.md`
- [ ] `tutorials/watch-the-server-talk.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)

## Final ledger sweep — the project's honesty check

- [ ] Every ledger in [`../../docs/`](../../docs/README.md) reviewed
      — *accept:* nothing is `planned` with no remaining phase; every unbuilt item is
        `out of scope` **with a reason**
- [ ] [`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md) coverage table
      updated with final numbers
- [ ] [`../../probe/corpus/quarantine/README.md`](../../probe/corpus/quarantine/README.md)
      ledger reviewed — each entry resolved or filed
- [ ] [`../../README.md`](../../README.md)'s parity tiers re-read against what was actually
      achieved, and corrected if it overstates
      — *accept:* the scaffold ends honest, which is the one thing it must not fail at
