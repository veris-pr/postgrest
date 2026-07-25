# TOREAD — pipeline (phase 1)

Read in this order. Each block sits immediately before the work it makes concrete.
Do not read ahead — [`HOWTO.md`](HOWTO.md) §3 onward will still be here.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. That is the point — the prediction is made from what you already believe,
and reading first destroys the only value it has.

## Before reading `App.hs`

**Curriculum:** [level 1](../../READING.md#level-1--reading-haskell) — you should
already be through Hutton 1–8 per the gate. Additionally, skim these two now
because `App.hs` uses both in its first 20 lines:

- `protolude`'s module docs on Hackage — what is in scope, since it is not `Prelude`
- `Typeclassopedia`, the `Functor` and `Applicative` sections — enough to read
  `<$>` and `<*>` without stopping

**Project docs:** [`docs/explanations/architecture.rst`](../../../docs/explanations/architecture.rst)
— upstream's own description of the shape you are about to read. Read it *before*
the source, then check it against the source. Any disagreement is a doc bug and a
candidate first contribution ([`../../PLAN.md`](../../PLAN.md) §7).

## Reading the source — the order matters

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Version.hs`](../../../src/PostgREST/Version.hs) | ~20 | warm-up; trivially complete |
| 2 | [`Main.hs`](../../../main/Main.hs) | 21 | the entry point, and *why* it sets line buffering |
| 3 | [`Network.hs`](../../../src/PostgREST/Network.hs) | ~40 | pure functions; the first thing you will port |
| 4 | [`App.hs`](../../../src/PostgREST/App.hs) — `run` (line 82) | ~60 | startup order: sockets, admin, listener, **initial cache load before the main socket opens** |
| 5 | [`App.hs`](../../../src/PostgREST/App.hs) — `postgrest` (147) | ~50 | the middleware stack and the error/role handling |
| 6 | [`App.hs`](../../../src/PostgREST/App.hs) — `postgrestResponse` (186) | ~60 | **the seven stages.** Read this three times. |
| 7 | [`App.hs`](../../../src/PostgREST/App.hs) — the rest | ~100 | sockets, `Vary`, `Retry-After`, liveness |
| 8 | [`Cors.hs`](../../../src/PostgREST/Cors.hs) | ~40 | the allowed-header list, which you must match exactly |
| 9 | [`Unix.hs`](../../../src/PostgREST/Unix.hs) | ~50 | domain sockets and the signal handler shape |

Read step 6 with a pen. For each of the seven stages write the **type** that crosses
the boundary — that list becomes `reference/stages.md` and it is the phase's real
deliverable.

**Do not follow the calls out of `App.hs`.** When you reach `Plan.actionPlan`, note
its type and move on. Descending into `Plan.hs` here is the single most common way
this phase turns into three phases.

## Before writing the ASGI app

**Curriculum:** [level 0](../../READING.md#level-0--the-python-you-will-lean-on) —
Starlette docs on applications, middleware, requests, responses. The middleware
nesting order specifically; upstream nests `traceHeader (cors (app))` and getting
this backwards is quiet until a preflight request exposes it.

**Support:** uvicorn docs on unix-socket binding and the `server_header` setting —
uvicorn sends its own `Server` header and you must override it.

## Before the lifecycle work

**Upstream source:** [`test/io/postgrest.py`](../../../test/io/postgrest.py) again,
now for its process-lifecycle handling rather than its launching. You read it in
phase 0; re-read the shutdown paths.

**Support:** Python `socket` and `signal` docs — `AF_UNIX`, socket modes, and what
is safe inside a handler.

## Before CORS

**Curriculum:** [level 6](../../READING.md#level-6--http-as-a-contract) — RFC 9110
on `Vary`, and the CORS preflight rules. Reference reading, not a chapter.

**Upstream source:** [`Cors.hs`](../../../src/PostgREST/Cors.hs) — short, and the
allowed-header list is data you must copy rather than derive.

## Alongside — start now, needed at phase 2

[level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface) — Rogov
chapters 1–3, and the PostgreSQL manual's **System Catalogs** chapter. Phase 2 is
1,650 lines of catalog work and is much smoother if `pg_class` and `pg_attribute`
are already familiar. Phase 1 leaves room for this; phase 2 will not.

---

## Prerequisite scaffold docs

None — this is the first build phase. From phase 2 onward this section lists your
own earlier explanation docs as required reading, which is how understanding
compounds rather than being re-derived.

The one exception: **your phase-0 `docs/probe/reference/verdicts.md`.** Re-read it
before running `probe run` here, so `NOT-IMPLEMENTED` versus `ERROR` is fresh. This
phase produces nothing but `NOT-IMPLEMENTED`, and you need to be certain that is
what you are seeing.

---

## Docs you will write

Phase 1 is open until all five are off `planned` in
[`../../docs/pipeline/README.md`](../../docs/pipeline/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `seven-stages.md` | explanation | **Diagram required.** All seven stages, the type crossing each boundary, the three rejection points. Ends with `In PostgREST`. |
| `config-is-re-read-per-request.md` | explanation | Why upstream re-reads config inside the handler, what it enables, what it costs. |
| `stages.md` | reference | Scope ledger: seven rows — stage, upstream function, input type, output type, port status. |
| `trace-one-request.md` | how-to | Response and its SQL side by side. |
| `serve-one-table.md` | tutorial | Empty database to a working GET. Written **last**, tested from a clean checkout. |

Both explanation docs are yours to write and are never delegated
([`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary)). The `In
PostgREST` sections are where this phase's understanding is banked, and in phase 2
they become required reading.
