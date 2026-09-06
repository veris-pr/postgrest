# TOREAD — pipeline

Phase 1's reading slice. Thin on purpose: this phase is about shape.

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/probe/explanation/predict-then-check.md`](../../docs/probe/explanation/predict-then-check.md)
  — written in Phase 0. Re-read it. The temptation to read the source before
  predicting peaks right now, when the source is finally interesting.

**From [`../../READING.md`](../../READING.md):**
- *Level 2 — HTTP*: RFC 9110 §15, status codes. You cannot predict a status you
  cannot name.

**External:**
- postgrest.org — the tutorial and the "Tables and Views" page. The user-facing
  surface only; you are predicting from a user's model, and its inadequacy is
  the point.

---

## Before reading `App.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 0 — Haskell*: Hutton chapters 1–8 finished, or the equivalent from
  CIS 194 weeks 1–6. Non-negotiable. Reading `App.hs` without this is decoding,
  not reading, and it is slow enough to end the study.

**From this repository:**
- [`README.md`](../../../README.md) at the repo root — what PostgREST claims to
  be, in its own words.

**Source:**
- [`src/PostgREST/App.hs`](../../../src/PostgREST/App.hs) — the whole file.
  Nothing else.

---

## Before the signature pass (stage 3)

**Source — signatures only, do not read bodies:**
- [`ApiRequest.hs:userApiRequest`](../../../src/PostgREST/ApiRequest.hs)
- [`Plan.hs:167 actionPlan`](../../../src/PostgREST/Plan.hs)
- [`Query.hs:mainQuery`](../../../src/PostgREST/Query.hs)
- [`MainTx.hs:91 mainTx`](../../../src/PostgREST/MainTx.hs)
- [`Response.hs:actionResponse`](../../../src/PostgREST/Response.hs)

**Also read the type definitions these mention** — `ActionPlan`
([`Plan.hs:131`](../../../src/PostgREST/Plan.hs)) and `Action`
([`ApiRequest/Types.hs:72`](../../../src/PostgREST/ApiRequest/Types.hs)). The
constructors alone; not their uses. Confusing these two is a documented trap.

**From [`../../READING.md`](../../READING.md):**
- *Level 0*: the monad-transformer notes in Diehl's *What I Wish I Knew When
  Learning Haskell*. `mainTx`'s signature uses `ExceptT`; you need to recognize
  it, not master it.

---

## Before probing (stage 4)

**From this repository:**
- [`test/io/test_sanity.py`](../../../test/io/test_sanity.py) — the simplest
  end-to-end assertions upstream makes. A short, useful sanity model.

---

## Deliberately not yet

- Any module body other than `App.hs`. Phase 1's value is entirely in *not*
  descending.
- `SchemaCache.hs`, `QueryParams.hs`, `SqlFragment.hs` — the three biggest files
  and the three most tempting. Phases 2, 3, and 5.
- postgrest.org's reference documentation. It will answer questions you have not
  earned yet, and predictions made from it measure the docs, not you.

---

## Docs you will write

In [`../../docs/pipeline/`](../../docs/pipeline/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `the-seven-stages.md` | explanation | The frame every later phase hangs on. **Diagram mandatory.** |
| `rejection-points.md` | reference | Scope ledger: what each stage can reject and with which code family |
| `middleware.md` | reference | Scope ledger: what wraps the pipeline, in order |

**`the-seven-stages.md` becomes required reading for every later module.** It is
the first entry in the compounding loop — every subsequent `TOREAD.md` points
back at it.
