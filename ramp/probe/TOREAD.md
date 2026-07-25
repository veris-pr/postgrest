# TOREAD — probe

Phase 0's reading slice. Read in this order; each block is placed immediately
before the work that makes it concrete.

Curriculum: [`../READING.md`](../READING.md) · Work order: [`HOWTO.md`](HOWTO.md)

---

## Before the gate

**Upstream's development environment** — [`nix/README.md`](../../nix/README.md),
the whole file, and §Testing closely. You need `postgrest-test-io` and
`postgrest-test-spec` working before anything else in this phase means anything.

**[`../CONTRIBUTING.md`](../../CONTRIBUTING.md)** — read it now rather than at
phase 12. In particular the **AI policy** at the top, which governs what may and
may not be sent upstream, and which shapes how you use
[`../KICKSTART.md`](../KICKSTART.md) from day one. See [`../PLAN.md`](../PLAN.md) §8.

## Before writing the adapter

**Curriculum:** [`../READING.md`](../READING.md)
[level 0](../READING.md#level-0--the-python-you-will-lean-on) — the `asyncio` and
`dataclasses` docs. You need `frozen=True` dataclasses and subprocess handling;
you do not need the concurrency material yet.

**Upstream source, and this is the important block:**

| File | Read for |
|---|---|
| [`test/io/postgrest.py`](../../test/io/postgrest.py) | **all of it.** Readiness-waiting, unix-socket sessions, cleanup of a dead process, per-process coverage. You are about to copy this. |
| [`test/io/config.py`](../../test/io/config.py) | `POSTGREST_BIN = shutil.which("postgrest")` — 40 lines, and the line that makes this whole project verifiable |
| [`test/io/conftest.py`](../../test/io/conftest.py) | the fixture set (`dburi`, `defaultenv`, `baseenv`, `metapostgrest`) you will reuse rather than reinvent |
| [`test/io/util.py`](../../test/io/util.py) | helpers worth not rewriting |
| [`test/io/test_sanity.py`](../../test/io/test_sanity.py) | the smallest complete example of an io test |

**Project docs:** [`docs/references/admin_server.rst`](../../docs/references/admin_server.rst)
— the readiness and liveness endpoints the adapter waits on.

## Before writing normalization

**Curriculum:** [level 9](../READING.md#level-9--testing-culture) — Claessen &
Hughes, *QuickCheck*. Short. Read it here rather than later: it is what pushes you
toward properties over hand-written examples, and normalization functions are
where properties are most obviously right (`normalize(normalize(x)) ==
normalize(x)`).

**Support:** Hypothesis docs, skimmed. You will want it in phases 3 and 5, and
knowing it exists now shapes how you write these functions.

**Upstream source:** [`test/io/__snapshots__/`](../../test/io/__snapshots__/) — how
upstream handles snapshot comparison, and what it chooses to normalize.

## Before writing trace

**Curriculum:** [level 2](../READING.md#level-2--postgres-as-a-system-not-an-interface)
— the PostgreSQL manual on **Error Reporting and Logging**: `log_statement`,
`log_line_prefix`, `log_min_duration_statement`. Reference reading, not a chapter.

**Upstream source:** [`test/io/fixtures/`](../../test/io/fixtures/) — the fixture
database you will trace against. [`nix/tools/withTools.nix`](../../nix/tools/withTools.nix)
— how `postgrest-with-pg-*` brings up a temporary database, which is the mechanism you
need to hook `log_statement` into.

## Before writing the runner

**Curriculum:** pytest docs on fixtures and parametrization
([level 9](../READING.md#level-9--testing-culture)).

**Upstream source:** [`nix/tools/tests.nix`](../../nix/tools/tests.nix) — how
upstream wires its test entry points. Useful for how the port's commands should
feel, and for phase 12 when you add a test upstream.

## Alongside, not before

**[level 1](../READING.md#level-1--reading-haskell) — reading Haskell.** Phase 0
writes no Haskell and reads little, which makes it the ideal phase to be working
through Hutton chapters 1–8 in the background. By phase 1 you need to read
[`App.hs`](../../src/PostgREST/App.hs) fluently, and phase 0 is the last phase that
leaves you room to prepare for that. Start now.

Warm up on the small pure ones: [`Version.hs`](../../src/PostgREST/Version.hs),
[`Debounce.hs`](../../src/PostgREST/Debounce.hs),
[`RangeQuery.hs`](../../src/PostgREST/RangeQuery.hs). The last is the self-test in
[`../PREREQUISITES.md`](../PREREQUISITES.md).

---

## Docs you will write

Named here so they are not a surprise at the end of the phase. Phase 0 is not done
until all three are off `planned` in `docs/probe/README.md`:

| Doc | Quadrant | What it must contain |
|---|---|---|
| `predict-then-check.md` | explanation | Why prediction precedes reading, and why a wrong prediction is the artifact rather than a mistake. Ends with its `In PostgREST` section describing what upstream's own suite does and does not verify. |
| `verdicts.md` | reference | Scope ledger: all five verdicts, their exit codes, and the rule for choosing between them. |
| `add-a-case.md` | how-to | Adding a corpus case, including why `expected:` is recorded and never written. |

Writing rules per quadrant are in `docs/probe/<quadrant>/HOWTO.md`.

**These are yours to write.** Explanation docs are never delegated — see
[`../KICKSTART.md`](../KICKSTART.md#the-delegation-boundary).
