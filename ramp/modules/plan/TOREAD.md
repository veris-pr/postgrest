# TOREAD — plan (phase 4)

Read in this order, each block immediately before the work it makes concrete.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. Draw the tree from what you know.

## Before reading `Plan/Types.hs`

**Project docs:** [`docs/references/api/resource_embedding.rst`](../../../docs/references/api/)
— upstream's user-facing account of embedding, including disambiguation and hints.
Read it *before* the source; it tells you what the feature is meant to do, and the
source tells you what it does. Note disagreements as you go — they are candidate doc
contributions ([`../../PLAN.md`](../../PLAN.md) §7).

## Reading the source — order matters

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs) | 123 | **read beside [`ApiRequest/Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs).** What `Coercible*` adds *is* what planning does |
| 2 | [`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs) | small | self-contained; your first port this phase |
| 3 | [`ReadPlan.hs`](../../../src/PostgREST/Plan/ReadPlan.hs) | | the tree node shape, before the code that builds it |
| 4 | [`MutatePlan.hs`](../../../src/PostgREST/Plan/MutatePlan.hs) | | write plans |
| 5 | [`CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs) | | RPC plans, argument mode |
| 6 | [`Plan.hs`](../../../src/PostgREST/Plan.hs) — **read path only** | 1,162 | first pass: `actionPlan` → the read branch → tree building → resolution |
| 7 | [`Plan.hs`](../../../src/PostgREST/Plan.hs) — everything else | | second pass: mutate, call, inspect, `legacyWarnings` |

**The two-pass split on `Plan.hs` is the method.** 1,162 lines read linearly produces
the sensation of having read it. Read the read path to completion first — it is the
path every other branch is a variation on.

**Where to stop.** When a `ReadPlanTree` is handed to
[`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs), stop. That is phase
5, and it is the descent that turns this phase into two.

## Before the cardinality work

**Curriculum:** re-read your own
[`docs/schemacache/explanation/relationship-inference.md`](../../docs/schemacache/README.md).
Cardinality was decided in phase 2; this phase consumes it. If that doc does not
restore the decision, fix it now — that is cheaper than debugging a planner against a
cache you no longer understand.

**Upstream tests, as specification:**

- [`EmbedDisambiguationSpec.hs`](../../../test/spec/Feature/Query/EmbedDisambiguationSpec.hs)
  — **the most important file for this phase.** Every ambiguity case and its expected
  hint text.
- [`EmbedInnerJoinSpec.hs`](../../../test/spec/Feature/Query/EmbedInnerJoinSpec.hs) —
  `!inner` semantics
- [`SpreadQueriesSpec.hs`](../../../test/spec/Feature/Query/SpreadQueriesSpec.hs) —
  spread embeds
- [`ComputedRelsSpec.hs`](../../../test/spec/Feature/Query/ComputedRelsSpec.hs) —
  computed relations
- [`RelatedQueriesSpec.hs`](../../../test/spec/Feature/Query/RelatedQueriesSpec.hs)
- [`AggregateFunctionsSpec.hs`](../../../test/spec/Feature/Query/AggregateFunctionsSpec.hs)

Read for **behavioural intent** only; log anything ported into
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before negotiation

**Curriculum:** [level 6](../../READING.md#level-6--http-as-a-contract) — RFC 9110's
content-negotiation section. Upstream cites RFC 7231 §3.4, which 9110 obsoletes; the
rules are equivalent and knowing both numbers avoids confusion at the source.

## Before `call_plan.py`

**Curriculum:** the PostgreSQL manual on function **argument modes** (`IN`, `OUT`,
`INOUT`, `VARIADIC`) and overloading. **Upstream source:**
[`RpcSpec.hs`](../../../test/spec/Feature/Query/RpcSpec.hs) — large, and the
specification of RPC behaviour.

## Alongside — needed at phase 5, which is the wall

[level 4](../../READING.md#level-4--relational-thinking-and-sql-generation) — this is
the last phase that leaves you room, and phase 5 is the one place where arriving
prepared visibly changes the duration:

- Fontaine, *The Art of PostgreSQL* — the query-writing chapters
- PostgreSQL manual: `SELECT`'s **`LATERAL`** section, read twice
- PostgreSQL manual: **JSON Functions and Operators** — `json_agg`,
  `json_build_object`, `row_to_json`
- CMU 15-445 lectures on query execution and joins

By the end of this phase you should be able to write, unaided, a query returning
authors each with a JSON array of their books using `LATERAL` and `json_agg`. That is
phase 5's entry gate and it is not optional.

---

## Prerequisite scaffold docs

Your own, required before building:

- [`docs/apirequest/explanation/parse-versus-resolve.md`](../../docs/apirequest/README.md)
  — **required.** This phase is the "resolve" half of the line you defined.
- [`docs/schemacache/explanation/relationship-inference.md`](../../docs/schemacache/README.md)
  — **required.** Cardinality flows from there to here.
- [`docs/apirequest/reference/query-grammar.md`](../../docs/apirequest/README.md) —
  the input shape.
- [`docs/apirequest/reference/operators.md`](../../docs/apirequest/README.md) — the
  operators you now resolve types for.

---

## Docs you will write

Phase 4 is open until all seven are off `planned` in
[`../../docs/plan/README.md`](../../docs/plan/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `the-embedding-tree.md` | explanation | **Diagram mandatory.** Request → tree, with cardinality per node. Phase 5 requires this. |
| `disambiguation.md` | explanation | Why 300, the exact hint format, how hints resolve it. |
| `coercion-resolution.md` | explanation | What is known after resolution that was not before, and what breaks without it. |
| `plan-types.md` | reference | **Scope ledger:** every `ActionPlan` variant and field, port status. |
| `negotiation.md` | reference | Available handlers, matching rules, every 406 condition. |
| `draw-an-embedding-tree.md` | how-to | The paper procedure, so you can predict before running. |
| `plan-a-three-level-request.md` | tutorial | **Last.** Clean checkout. |

All three explanation docs are yours and never delegated
([`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary)).
`the-embedding-tree.md` becomes required reading for phase 5 — write it for someone
who has forgotten everything, because that will be you.
